"""
NourishOS FastAPI backend (primary demo surface).

Serves the Miami-Dade tract extract from data/processed/tract_scores.csv and
data/sample/tract_geometry.geojson in demo mode, reusing the same evidence-pack
and planner services as the Streamlit reference implementation (app/).

Mode labeling is contractual:
  - DEMO_MODE=true (default) -> bundled public-data extract, NOT a live
    Snowflake session.
  - Live Snowflake only when credentials exist in .env and DEMO_MODE=false.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from threading import Lock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, HTTPException, Request, Response  # noqa: E402
from fastapi.responses import RedirectResponse  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from starlette.background import BackgroundTask  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

from app.services.ai_planner import LANGS, STAKEHOLDERS, get_planner  # noqa: E402
from app.services.campaigns import (  # noqa: E402
    append_campaign_event,
    append_intake,
    append_query_params,
    build_campaign_links,
    campaign_analytics,
    campaign_persistence_info,
    intake_summary,
    persistence_info as intake_persistence_info,
)
from app.services.data_provider import get_provider  # noqa: E402
from app.services.evidence_pack import build_evidence_pack  # noqa: E402
from app.services.lead_status import (  # noqa: E402
    append_status_event,
    auth_required as lead_status_auth_required,
    lead_status_snapshot,
    write_enabled as lead_status_write_enabled,
)
from app.services.operational_store import OperationalStoreError  # noqa: E402
from app.services.outreach import SEEDED_TARGETS, build_outreach_packet, flyer_svg  # noqa: E402
from app.services.party_connections import (  # noqa: E402
    append_connection_event,
    auth_required as party_connection_auth_required,
    party_connection_snapshot,
    write_enabled as party_connection_write_enabled,
)
from app.services.outreach_review import (  # noqa: E402
    append_review,
    auth_required as outreach_review_auth_required,
    review_queue as outreach_review_queue,
    review_state as outreach_review_state,
    write_enabled as outreach_review_write_enabled,
)
from app.services.roadmap import (  # noqa: E402
    append_activity,
    build_roadmap,
    operator_token_configured,
    persistence_info,
    rate_limit as roadmap_rate_limit,
    read_activity,
    valid_operator_token,
    write_requires_operator_token,
)  # noqa: E402

app = FastAPI(title="NourishOS API", version="prototype.v0.1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # hackathon demo: frontend runs on any local/static host
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1024)

LAYER_COLUMNS = [
    ("score_food_access_gap_score", "Food Access Gap", "higher_need"),
    ("score_affordability_need_score", "Affordability Need", "higher_need"),
    ("score_nutrition_health_burden_score", "Nutrition-Health Burden", "higher_need"),
    ("score_production_opportunity_score", "Production Opportunity", "higher_opportunity"),
    ("score_resilience_risk_score", "Resilience Risk", "higher_risk"),
    ("score_food_sovereignty_score", "Food Sovereignty Score", "higher_need"),
    ("score_intervention_priority_score", "Intervention Priority", "higher_priority"),
]

provider = get_provider()


def _f(v):
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "mode": provider.mode,
        "mode_label": provider.mode_label,
        "methodology_version": "prototype.v0.1",
        "tracts": len(provider.scores),
        "layers": [c for c, _, _ in LAYER_COLUMNS],
    }


@app.get("/api/summary")
def summary():
    rows = provider.scores
    fs = [_f(r.get("score_food_sovereignty_score")) for r in rows]
    fs = [v for v in fs if v is not None]
    priority = sorted(
        ({"geography_id": r["geography_id"],
          "intervention_priority_score": _f(r.get("score_intervention_priority_score")),
          "food_sovereignty_score": _f(r.get("score_food_sovereignty_score"))}
         for r in rows),
        key=lambda d: d["intervention_priority_score"] or 0, reverse=True)[:10]
    return {
        "mode": provider.mode,
        "mode_label": provider.mode_label,
        "methodology_version": "prototype.v0.1",
        "tract_count": len(rows),
        "mean_food_sovereignty_score": round(sum(fs) / len(fs), 1) if fs else None,
        "lila_tracts": sum(1 for r in rows if _f(r.get("low_income_low_access_flag")) == 1.0),
        "top_priority_geographies": priority,
        "sources": provider.source_registry(),
    }


class LeadStatusRequest(BaseModel):
    status: str = Field(min_length=3, max_length=40)
    actor: str = Field(min_length=1, max_length=120)
    notes: str = Field(default="", max_length=1000)


class PartyConnectionRequest(BaseModel):
    action: str = Field(min_length=3, max_length=40)
    actor: str = Field(min_length=1, max_length=120)
    notes: str = Field(default="", max_length=1000)
    operator_rationale: str = Field(default="", max_length=1000)


@app.get("/api/leads")
def leads(limit: int = 12, lila_only: bool = False):
    """Ranked economic-development leads: where unmet need meets production
    opportunity. Prototype heuristic (see methodology_note) — not a validated
    economic index, and every figure comes straight from the scored extract.
    """
    need_dims = [
        ("score_food_access_gap_score", "Food Access Gap"),
        ("score_affordability_need_score", "Affordability Need"),
        ("score_nutrition_health_burden_score", "Nutrition-Health Burden"),
    ]
    out = []
    for r in provider.scores:
        if lila_only and _f(r.get("low_income_low_access_flag")) != 1.0:
            continue
        need_vals = [(lbl, _f(r.get(col))) for col, lbl in need_dims]
        need_vals = [(lbl, v) for lbl, v in need_vals if v is not None]
        opportunity = _f(r.get("score_production_opportunity_score"))
        if not need_vals or opportunity is None:
            continue
        need_index = round(sum(v for _, v in need_vals) / len(need_vals), 1)
        lead_score = round(0.55 * need_index + 0.45 * opportunity, 1)
        drivers = sorted(need_vals, key=lambda kv: kv[1], reverse=True)[:2]
        out.append({
            "geography_id": r["geography_id"],
            "lead_score": lead_score,
            "need_index": need_index,
            "opportunity_index": round(opportunity, 1),
            "intervention_priority_score": _f(r.get("score_intervention_priority_score")),
            "population": _f(r.get("population")),
            "low_income_low_access": _f(r.get("low_income_low_access_flag")) == 1.0,
            "median_income": _f(r.get("median_income")),
            "poverty_rate": _f(r.get("poverty_rate")),
            "drivers": [{"label": lbl, "value": round(v, 1)} for lbl, v in drivers],
            "rationale": (
                f"Need {need_index} (driven by {drivers[0][0]}) with production "
                f"opportunity {round(opportunity, 1)} — unmet demand and land/"
                f"production leverage coincide."
            ),
        })
    out.sort(key=lambda d: d["lead_score"], reverse=True)
    return {
        "methodology_note": (
            "Prototype lead score = 0.55 × mean(access gap, affordability need, "
            "nutrition-health burden) + 0.45 × production opportunity. A screening "
            "heuristic to prioritise outreach, not a forecast of impact."
        ),
        "count": len(out),
        "leads": out[: max(1, min(limit, 200))],
    }


class OutreachReviewRequest(BaseModel):
    artifact_type: str = Field(min_length=3, max_length=40)
    action: str = Field(min_length=5, max_length=40)
    actor: str = Field(min_length=1, max_length=120)
    notes: str = Field(default="", max_length=1000)


@app.get("/api/leads/status")
def get_lead_statuses(request: Request):
    require_lead_status_operator(request)
    return lead_status_snapshot(provider.mode)


@app.post("/api/leads/{geoid}/status", status_code=201)
def post_lead_status(geoid: str, payload: LeadStatusRequest, request: Request):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    require_lead_status_operator(request)
    if not lead_status_write_enabled(provider.mode):
        raise HTTPException(403, "Lead status writes are disabled outside demo/development mode")
    client_host = request.client.host if request.client else "unknown"
    if not roadmap_rate_limit(client_host, limit=30, bucket="lead_status_write"):
        raise HTTPException(429, "Lead status write rate limit reached; retry in a minute")
    try:
        record = append_status_event({**payload.model_dump(), "geography_id": str(geoid)})
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except (OSError, OperationalStoreError) as exc:
        detail = str(exc) if isinstance(exc, OperationalStoreError) else "lead status persistence failed"
        raise HTTPException(503, detail) from exc
    return {
        "ok": True,
        "record": record,
        "lead_statuses": lead_status_snapshot(provider.mode),
    }


@app.get("/api/leads/{geoid}/party-connections")
def get_party_connections(geoid: str, request: Request):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    require_party_connection_operator(request)
    return party_connection_snapshot(str(geoid), provider.mode)


@app.post("/api/leads/{geoid}/party-connections/{party_id}", status_code=201)
def post_party_connection(geoid: str, party_id: str, payload: PartyConnectionRequest, request: Request):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    if party_id not in {target["id"] for target in SEEDED_TARGETS}:
        raise HTTPException(404, f"Unknown party match {party_id}")
    require_party_connection_operator(request)
    if not party_connection_write_enabled(provider.mode):
        raise HTTPException(403, "Party connection writes are disabled outside demo/development mode")
    client_host = request.client.host if request.client else "unknown"
    if not roadmap_rate_limit(client_host, limit=40, bucket="party_connection_write"):
        raise HTTPException(429, "Party connection write rate limit reached; retry in a minute")
    try:
        record = append_connection_event({**payload.model_dump(), "geography_id": str(geoid), "party_id": party_id})
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except (OSError, OperationalStoreError) as exc:
        detail = str(exc) if isinstance(exc, OperationalStoreError) else "party connection persistence failed"
        raise HTTPException(503, detail) from exc
    return {
        "ok": True,
        "record": record,
        "party_connections": party_connection_snapshot(str(geoid), provider.mode),
    }


@app.get("/api/review-queue")
def get_outreach_review_queue(request: Request, limit: int = 25):
    require_outreach_review_operator(request)
    ranked = leads(limit=limit)["leads"]
    return outreach_review_queue(ranked, provider.mode)


@app.get("/api/outreach/{geoid}")
def outreach(geoid: str, request: Request):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    return build_outreach_packet(row, str(request.base_url))


@app.get("/api/outreach/{geoid}/flyer.svg")
def outreach_flyer(geoid: str, request: Request, lang: str = "en"):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    packet = build_outreach_packet(row, str(request.base_url))
    return Response(content=flyer_svg(packet, language=lang), media_type="image/svg+xml")


def require_operator_credential(request: Request, required: bool, bucket: str, label: str):
    if not required:
        return
    if operator_token_configured() and valid_operator_token(request.headers.get("authorization")):
        return
    client_host = request.client.host if request.client else "unknown"
    if not roadmap_rate_limit(client_host, limit=10, bucket=bucket):
        raise HTTPException(429, f"{label} authentication rate limit reached; retry in a minute")
    if not operator_token_configured():
        raise HTTPException(403, f"{label} persistence requires ROADMAP_OPERATOR_TOKEN to be configured")
    raise HTTPException(401, f"Valid bearer operator token required for {label.lower()}")


def require_outreach_review_operator(request: Request):
    require_operator_credential(request, outreach_review_auth_required(), "outreach_review_auth", "Outreach review")


def require_lead_status_operator(request: Request):
    require_operator_credential(request, lead_status_auth_required(), "lead_status_auth", "Lead status")


def require_party_connection_operator(request: Request):
    require_operator_credential(request, party_connection_auth_required(), "party_connection_auth", "Party connection")


@app.get("/api/outreach/{geoid}/review")
def get_outreach_review(geoid: str, request: Request):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    require_outreach_review_operator(request)
    return outreach_review_state(str(geoid), provider.mode)


@app.post("/api/outreach/{geoid}/review", status_code=201)
def post_outreach_review(geoid: str, payload: OutreachReviewRequest, request: Request):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    require_outreach_review_operator(request)
    if not outreach_review_write_enabled(provider.mode):
        raise HTTPException(403, "Outreach review writes are disabled outside demo/development mode")
    client_host = request.client.host if request.client else "unknown"
    if not roadmap_rate_limit(client_host, limit=20, bucket="outreach_review_write"):
        raise HTTPException(429, "Outreach review write rate limit reached; retry in a minute")
    try:
        record = append_review({**payload.model_dump(), "geography_id": str(geoid)})
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except (OSError, OperationalStoreError) as exc:
        detail = str(exc) if isinstance(exc, OperationalStoreError) else "outreach review persistence failed"
        raise HTTPException(503, detail) from exc
    return {
        "ok": True,
        "record": record,
        "review": outreach_review_state(str(geoid), provider.mode),
    }


@app.get("/api/geojson")
def geojson():
    fc = provider.scored_geometry()
    # Flatten scores to top-level properties for MapLibre data expressions.
    for f in fc.get("features", []):
        scores = f["properties"].pop("scores", {})
        f["properties"].update(scores)
    return fc


@app.get("/api/geographies")
def geographies():
    return provider.list_geographies()


@app.get("/api/geography/{geoid}")
def geography(geoid: str):
    row = provider.get_geography(str(geoid))  # GEOIDs stay strings end to end
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    return build_evidence_pack(row)


class PlanRequest(BaseModel):
    geography_id: str = Field(min_length=11, max_length=11)  # tract GEOID, kept as string
    audience: str
    language: str = "en"


class RoadmapActivityRequest(BaseModel):
    type: str = Field(min_length=2, max_length=80)
    node: str = Field(default="", max_length=120)
    actor: str = Field(min_length=1, max_length=120)
    text: str = Field(min_length=1, max_length=1000)
    details: dict = Field(default_factory=dict)


class CommunityIntakeRequest(BaseModel):
    geography_id: str = Field(min_length=11, max_length=11)
    intake_type: str = Field(min_length=2, max_length=80)
    language: str = Field(default="en", min_length=2, max_length=8)
    message: str = Field(min_length=10, max_length=1200)
    community_role: str | None = Field(default=None, max_length=120)
    contact: str | None = Field(default=None, max_length=160)
    contact_permission: bool = False
    consent_to_use: bool
    campaign: dict = Field(default_factory=dict)


# Plan generation can call a paid inference endpoint when Gemma is configured.
# Cache repeat requests and apply a conservative process-local rate limit so the
# unauthenticated hackathon demo cannot be used to drain operator quota.
PLAN_CACHE = {}
PLAN_REQUEST_TIMES = {}
PLAN_LOCK = Lock()
PLAN_RATE_LIMIT = int(os.getenv("PLAN_RATE_LIMIT_PER_MINUTE", "12"))


def _plan_rate_check(client_key):
    now = time.monotonic()
    with PLAN_LOCK:
        times = PLAN_REQUEST_TIMES.setdefault(client_key, [])
        while times and now - times[0] > 60:
            times.pop(0)
        if len(times) >= PLAN_RATE_LIMIT:
            raise HTTPException(429, "Plan generation rate limit reached; retry in a minute")
        times.append(now)
        if len(PLAN_REQUEST_TIMES) > 5000:
            PLAN_REQUEST_TIMES.pop(next(iter(PLAN_REQUEST_TIMES)), None)


def _evidence_fingerprint(row):
    payload = json.dumps(row, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


@app.post("/api/plan")
def plan(req: PlanRequest, request: Request):
    audience = {"state_econ_dev": "state"}.get(req.audience, req.audience)
    if audience not in STAKEHOLDERS or req.language not in LANGS:
        raise HTTPException(422, "Unsupported audience or language")
    row = provider.get_geography(str(req.geography_id))
    if row is None:
        raise HTTPException(404, f"Unknown geography {req.geography_id}")
    cache_key = (str(req.geography_id), audience, req.language, _evidence_fingerprint(row))
    if cache_key in PLAN_CACHE:
        return PLAN_CACHE[cache_key]
    client_host = request.client.host if request.client else "unknown"
    _plan_rate_check(client_host)
    pack = build_evidence_pack(row)
    planner, provider_status = get_planner()
    text, meta = planner.generate(pack, audience, req.language)
    meta["provider_status"] = provider_status
    result = {"plan_markdown": text, "meta": meta, "geography_id": str(req.geography_id),
              "audience": audience, "language": req.language}
    if len(PLAN_CACHE) < 1000 and "gemma_error" not in meta:
        PLAN_CACHE[cache_key] = result
    return result


@app.get("/api/campaigns/{geoid}")
def campaign_links(geoid: str, request: Request):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    return build_campaign_links(str(geoid), str(request.base_url))


@app.get("/api/campaigns/{geoid}/scan")
def campaign_scan_redirect(geoid: str, request: Request, lang: str | None = None):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    links = build_campaign_links(str(geoid), str(request.base_url))
    client_host = request.client.host if request.client else "unknown"
    target_url = links["qr_target_url"]
    if lang in {"en", "es", "ht"} and links["qr_target_type"] == "native_intake":
        target_url = append_query_params(target_url, {"lang": lang})
    response = RedirectResponse(target_url, status_code=307)

    if campaign_persistence_info(provider.mode)["write_enabled"] and roadmap_rate_limit(client_host, limit=30, bucket="campaign_scan"):
        def record_scan_event():
            try:
                append_campaign_event(str(geoid), links["qr_target_type"])
            except (ValueError, OSError, OperationalStoreError):
                pass

        response.background = BackgroundTask(record_scan_event)
    return response


@app.get("/api/campaigns/{geoid}/analytics")
def get_campaign_analytics(geoid: str):
    row = provider.get_geography(str(geoid))
    if row is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    return campaign_analytics(str(geoid), provider.mode)


@app.post("/api/intake", status_code=201)
def post_community_intake(req: CommunityIntakeRequest, request: Request):
    info = intake_persistence_info(provider.mode)
    if not info["write_enabled"]:
        detail = (
            "Community intake writes are disabled by explicit configuration"
            if info.get("database_configured")
            else "Community intake writes are disabled outside demo/development mode"
        )
        raise HTTPException(403, detail)
    row = provider.get_geography(str(req.geography_id))
    if row is None:
        raise HTTPException(404, f"Unknown geography {req.geography_id}")
    client_host = request.client.host if request.client else "unknown"
    if not roadmap_rate_limit(client_host, limit=12, bucket="community_intake"):
        raise HTTPException(429, "Community intake rate limit reached; retry in a minute")
    try:
        record = append_intake(req.model_dump())
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except (OSError, OperationalStoreError) as exc:
        raise HTTPException(503, f"Intake store unavailable: {exc.__class__.__name__}") from exc
    return {
        "submission": {
            "id": record["id"],
            "received_at": record["received_at"],
            "review_state": record["review_state"],
            "geography_id": record["geography_id"],
            "intake_type": record["intake_type"],
            "language": record["language"],
        },
        "persistence": info,
        "review_boundary": "Submission is unreviewed operational intake; it does not trigger automated contact, outreach or petition delivery.",
    }


@app.get("/api/intake/summary")
def get_community_intake_summary(geoid: str | None = None):
    if geoid is not None and provider.get_geography(str(geoid)) is None:
        raise HTTPException(404, f"Unknown geography {geoid}")
    return intake_summary(geoid)


@app.get("/api/roadmap")
def roadmap():
    return build_roadmap(provider.mode)


@app.get("/api/roadmap/readiness")
def roadmap_readiness():
    data = build_roadmap(provider.mode, activity_limit=20)
    return {
        "generated_at": data["generated_at"],
        "readiness_gates": data["readiness_gates"],
        "sentinel_counts": data["sentinel"]["counts"],
    }


@app.get("/api/roadmap/architecture")
def roadmap_architecture():
    data = build_roadmap(provider.mode, activity_limit=5)
    return {
        "schema_version": data["schema_version"],
        "canonical_source": data["canonical_source"],
        "node_kinds": sorted({node["kind"] for node in data["nodes"]}),
        "edge_types": sorted({edge["type"] for edge in data["edges"]}),
        "activity_model": data["activity_model"],
        "persistence": data["activity"]["persistence"],
        "endpoints": [
            "GET /api/roadmap",
            "GET /api/roadmap/readiness",
            "GET /api/roadmap/activity",
            "POST /api/roadmap/activity",
            "GET /api/roadmap/architecture",
            "GET /api/roadmap/sentinel",
        ],
        "review_boundary": "Agents may report progress and prepare artifacts; external communications, petitions, publication and commitments remain human-approved.",
    }


@app.get("/api/roadmap/sentinel")
def roadmap_sentinel():
    return build_roadmap(provider.mode, activity_limit=5)["sentinel"]


@app.get("/api/roadmap/activity")
def roadmap_activity(limit: int = 100, node: str = "", type: str = "", actor: str = "", q: str = ""):
    events, errors = read_activity()
    filtered = []
    needle = q.lower().strip()
    for event in reversed(events):
        if node and event.get("node") != node:
            continue
        if type and event.get("type") != type:
            continue
        if actor and event.get("actor") != actor:
            continue
        if needle and needle not in (event.get("text", "") + " " + event.get("type", "")).lower():
            continue
        filtered.append(event)
        if len(filtered) >= max(1, min(limit, 500)):
            break
    return {
        "events": filtered,
        "count": len(events),
        "errors": errors,
        "persistence": persistence_info(provider.mode),
    }


@app.post("/api/roadmap/activity", status_code=201)
def post_roadmap_activity(req: RoadmapActivityRequest, request: Request):
    info = persistence_info(provider.mode)
    if not info["write_enabled"]:
        detail = (
            "Roadmap activity writes are disabled by explicit configuration"
            if info.get("database_configured")
            else "Roadmap activity writes are disabled outside demo/development mode"
        )
        raise HTTPException(403, detail)
    client_host = request.client.host if request.client else "unknown"
    if write_requires_operator_token(req.type) or info.get("database_configured"):
        if not roadmap_rate_limit(client_host, bucket="auth_attempt"):
            raise HTTPException(429, "Roadmap authentication rate limit reached; retry in a minute")
        if not operator_token_configured():
            raise HTTPException(403, "Roadmap database-backed activity writes require ROADMAP_OPERATOR_TOKEN to be configured")
        if not valid_operator_token(request.headers.get("authorization")):
            raise HTTPException(401, "Valid bearer operator token required for protected roadmap activity")
    if not roadmap_rate_limit(client_host):
        raise HTTPException(429, "Roadmap activity rate limit reached; retry in a minute")
    try:
        event = append_activity(req.type, req.node, req.actor, req.text, req.details)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except (OSError, OperationalStoreError) as exc:
        raise HTTPException(503, f"Activity store unavailable: {exc.__class__.__name__}") from exc
    return {"event": event, "persistence": info, "review_boundary": "operational activity only; not a security audit log"}


# Static hosting of the built frontend (npm run build) — one process serves the
# UI and the API on the same origin. Mounted last so /api routes take priority.
_DIST = ROOT / "frontend" / "dist"
if _DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_DIST), html=True), name="frontend")
