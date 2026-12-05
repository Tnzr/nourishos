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
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, HTTPException  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

from app.services.ai_planner import get_planner  # noqa: E402
from app.services.data_provider import get_provider  # noqa: E402
from app.services.evidence_pack import build_evidence_pack  # noqa: E402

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


@app.post("/api/plan")
def plan(req: PlanRequest):
    row = provider.get_geography(str(req.geography_id))
    if row is None:
        raise HTTPException(404, f"Unknown geography {req.geography_id}")
    pack = build_evidence_pack(row)
    planner, provider_status = get_planner()
    text, meta = planner.generate(pack, req.audience, req.language)
    meta["provider_status"] = provider_status
    return {"plan_markdown": text, "meta": meta, "geography_id": str(req.geography_id),
            "audience": req.audience, "language": req.language}


# Static hosting of the built frontend (npm run build) — one process serves the
# UI and the API on the same origin. Mounted last so /api routes take priority.
_DIST = ROOT / "frontend" / "dist"
if _DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_DIST), html=True), name="frontend")
