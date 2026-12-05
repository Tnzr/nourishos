"""NourishOS FastAPI backend for the React hackathon demo.

Serves the frozen, real public-data extract in DEMO mode. The API is explicit
that this is not a live Snowflake session unless Snowflake credentials and
integration are configured.
"""
from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SCORES_CSV = DATA / "processed" / "tract_scores.csv"
GEOMETRY_JSON = DATA / "sample" / "tract_geometry.geojson"
REGISTRY_JSON = DATA / "sample" / "source_registry.json"
FRONTEND_DIST = ROOT / "frontend" / "dist"
METHODOLOGY_VERSION = "prototype.v0.1"

LAYERS = [
    {
        "id": "score_food_access_gap_score",
        "label": "Food Access Gap",
        "kind": "need",
        "description": "Higher means worse access / greater access need",
        "color": "#ff6b6b",
    },
    {
        "id": "score_affordability_need_score",
        "label": "Affordability Need",
        "kind": "need",
        "description": "Higher means greater economic need",
        "color": "#ffb86b",
    },
    {
        "id": "score_nutrition_health_burden_score",
        "label": "Nutrition-Health Burden",
        "kind": "need",
        "description": "Higher means greater diet-sensitive health burden",
        "color": "#f15bb5",
    },
    {
        "id": "score_production_opportunity_score",
        "label": "Production Opportunity",
        "kind": "capacity",
        "description": "Higher means stronger local production opportunity",
        "color": "#2ec4b6",
    },
    {
        "id": "score_resilience_risk_score",
        "label": "Resilience Risk",
        "kind": "need",
        "description": "Higher means greater hazard / resilience risk",
        "color": "#9b5de5",
    },
    {
        "id": "score_food_sovereignty_score",
        "label": "Food Sovereignty Score",
        "kind": "capacity",
        "description": "Higher means stronger prototype composite capacity",
        "color": "#43aa8b",
    },
    {
        "id": "score_intervention_priority_score",
        "label": "Intervention Priority",
        "kind": "need",
        "description": "Higher means higher prototype intervention priority",
        "color": "#f9c74f",
    },
]

RAW_INDICATORS = [
    ("population", "Population", "count", "cdc_places_2025"),
    ("total_population_18plus", "Adult population", "count", "cdc_places_2025"),
    ("diabetes_rate", "Diabetes prevalence", "percent", "cdc_places_2025"),
    ("obesity_rate", "Obesity prevalence", "percent", "cdc_places_2025"),
    ("high_blood_pressure_rate", "High blood pressure", "percent", "cdc_places_2025"),
    ("poor_physical_health_rate", "Poor physical health", "percent", "cdc_places_2025"),
    ("disability_rate", "Disability prevalence", "percent", "cdc_places_2025"),
    ("food_insecurity_social_need_rate", "Food insecurity social-need measure", "percent", "cdc_places_2025"),
    ("snap_participation_rate", "SNAP participation social-need measure", "percent", "cdc_places_2025"),
    ("low_income_low_access_flag", "Low-income / low-access flag", "0/1", "usda_sram_2025"),
    ("low_access_population", "Population in low-access area", "count", "usda_sram_2025"),
    ("low_income_low_access_share", "Low-income low-access share", "ratio", "usda_sram_2025"),
    ("nri_risk_score", "FEMA NRI risk score", "score", "fema_nri_county"),
    ("nri_social_vulnerability_score", "FEMA social vulnerability", "score", "fema_nri_county"),
    ("nri_community_resilience_score", "FEMA community resilience", "score", "fema_nri_county"),
    ("median_income", "Median household income", "dollars", "census_acs_2023"),
    ("poverty_rate", "Poverty rate", "percent", "census_acs_2023"),
    ("no_vehicle_rate", "Households without vehicle", "percent", "census_acs_2023"),
    ("no_internet_rate", "Households without internet", "percent", "census_acs_2023"),
]

DERIVED_KEYS = [layer["id"] for layer in LAYERS]


def number(value: Any) -> float | None:
    try:
        if value in (None, ""):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def fmt(value: Any, digits: int = 1) -> str:
    v = number(value)
    if v is None:
        return "N/A"
    if abs(v) >= 1000:
        return f"{v:,.0f}"
    return f"{v:.{digits}f}".rstrip("0").rstrip(".")


def load_rows() -> list[dict[str, Any]]:
    if not SCORES_CSV.exists():
        raise RuntimeError("data/processed/tract_scores.csv is missing")
    rows: list[dict[str, Any]] = []
    with SCORES_CSV.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            item: dict[str, Any] = dict(row)
            item["geography_id"] = str(row["geography_id"])
            tract_code = item["geography_id"][-6:]
            item["name"] = row.get("name") or f"Miami-Dade Census Tract {tract_code}"
            for key in set(row.keys()):
                if key.endswith("_score") or key.startswith("norm_") or key in {x[0] for x in RAW_INDICATORS}:
                    item[key] = number(row.get(key))
            rows.append(item)
    return rows


def load_geometry() -> dict[str, Any]:
    if not GEOMETRY_JSON.exists():
        return {"type": "FeatureCollection", "features": []}
    return json.loads(GEOMETRY_JSON.read_text(encoding="utf-8"))


def load_registry() -> list[dict[str, Any]]:
    if not REGISTRY_JSON.exists():
        return []
    return json.loads(REGISTRY_JSON.read_text(encoding="utf-8"))


ROWS = load_rows()
GEOMETRY = load_geometry()
REGISTRY = load_registry()
ROW_BY_ID = {row["geography_id"]: row for row in ROWS}

app = FastAPI(title="NourishOS API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PlanRequest(BaseModel):
    geography_id: str
    stakeholder: str = "community_org"
    language: str = "en"
    focus: str = "all"


def score_summary(row: dict[str, Any]) -> dict[str, Any]:
    return {
        layer["id"].replace("score_", "").replace("_score", ""): {
            "value": row.get(layer["id"]),
            "label": layer["label"],
            "interpretation": layer["description"],
            "kind": layer["kind"],
        }
        for layer in LAYERS
    }


def evidence_pack(row: dict[str, Any]) -> dict[str, Any]:
    indicators = []
    missing = []
    for key, label, unit, source_id in RAW_INDICATORS:
        value = row.get(key)
        norm = row.get(f"norm_{key}")
        if value is None:
            missing.append({"id": key, "label": label, "status": "not available for this geography"})
        indicators.append(
            {
                "id": key,
                "label": label,
                "raw_value": value if value is not None else "N/A",
                "unit": unit,
                "normalized_value": norm if norm is not None else "N/A",
                "source_id": source_id,
                "confidence": "medium" if source_id == "cdc_places_2025" else "high",
                "year": "2025" if source_id in {"cdc_places_2025", "usda_sram_2025"} else "2019-2023",
            }
        )
    caveats = [
        "Composite scores use prototype percentile methodology and are not validated for policy use.",
        "CDC PLACES measures are model-based small-area estimates, not census measurements.",
        "FEMA NRI values are county-context inputs, not tract-specific hazard measurements.",
        "Census economic/transport inputs are missing in this demo extract and remain N/A rather than zero.",
    ]
    return {
        "schema_version": "nourishos.evidence.v1",
        "geography": {
            "id": row["geography_id"],
            "level": "tract",
            "name": row["name"],
            "state": "FL",
            "county": "Miami-Dade",
        },
        "methodology": {
            "version": row.get("score_methodology_version") or METHODOLOGY_VERSION,
            "normalized_scale": "0-100 percentile within Miami-Dade tracts",
            "disclaimer": "Prototype composite methodology; not yet validated for policy use.",
        },
        "indicators": indicators,
        "derived_scores": score_summary(row),
        "sources": REGISTRY,
        "missing_data": missing,
        "caveats": caveats,
        "data_completeness_score": row.get("data_completeness_score"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"ok": True, "rows": len(ROWS), "mode": "demo"}


@app.get("/api/summary")
def summary() -> dict[str, Any]:
    populated = {layer["id"]: sum(1 for row in ROWS if row.get(layer["id"]) is not None) for layer in LAYERS}
    top = sorted(
        (row for row in ROWS if row.get("score_intervention_priority_score") is not None),
        key=lambda row: row["score_intervention_priority_score"],
        reverse=True,
    )[:5]
    return {
        "product": "NourishOS",
        "subtitle": "Food Sovereignty Intelligence Platform",
        "mode": "demo",
        "mode_label": "DEMO MODE — frozen real public-data extract, not live Snowflake",
        "methodology_version": METHODOLOGY_VERSION,
        "geography": {"state": "Florida", "county": "Miami-Dade", "tract_count": len(ROWS)},
        "layers": LAYERS,
        "layer_populated_counts": populated,
        "sources": REGISTRY,
        "top_priority": [
            {
                "geography_id": row["geography_id"],
                "name": row["name"],
                "score": row.get("score_intervention_priority_score"),
            }
            for row in top
        ],
    }


@app.get("/api/geojson")
def geojson() -> dict[str, Any]:
    features = []
    for feature in GEOMETRY.get("features", []):
        geoid = str(feature.get("properties", {}).get("geography_id"))
        row = ROW_BY_ID.get(geoid)
        if not row:
            continue
        props: dict[str, Any] = {
            "geography_id": geoid,
            "name": row["name"],
            "population": row.get("population"),
            "data_completeness_score": row.get("data_completeness_score"),
        }
        for key in DERIVED_KEYS:
            value = row.get(key)
            if value is not None:
                props[key] = value
        features.append({"type": "Feature", "properties": props, "geometry": feature["geometry"]})
    return {"type": "FeatureCollection", "features": features}


@app.get("/api/geographies")
def geographies() -> list[dict[str, Any]]:
    return [
        {
            "geography_id": row["geography_id"],
            "name": row["name"],
            "population": row.get("population"),
            "intervention_priority": row.get("score_intervention_priority_score"),
            "food_sovereignty": row.get("score_food_sovereignty_score"),
            "data_completeness": row.get("data_completeness_score"),
        }
        for row in sorted(ROWS, key=lambda item: item.get("score_intervention_priority_score") or -1, reverse=True)
    ]


@app.get("/api/geography/{geoid}")
def geography(geoid: str) -> dict[str, Any]:
    row = ROW_BY_ID.get(str(geoid))
    if not row:
        raise HTTPException(status_code=404, detail="Geography not found")
    return evidence_pack(row)


def source_value(row: dict[str, Any], key: str) -> str:
    return fmt(row.get(key))


def render_plan(row: dict[str, Any], req: PlanRequest) -> str:
    names = {
        "community_org": "community organization / food council",
        "city_county": "city/county planner",
        "resident": "resident / community member",
        "state": "state / economic-development official",
    }
    audience = names.get(req.stakeholder, req.stakeholder)
    es = req.language == "es"
    title = "Plan de Desarrollo de Soberanía Alimentaria" if es else "Food Sovereignty Development Plan"
    lines = [
        f"# {title} — {row['name']}",
        "",
        f"*Audience: {audience} · Provider: template_fallback · Methodology: {METHODOLOGY_VERSION} · This is deterministic evidence-bound output, not Gemma output.*",
        "",
        "## Evidence snapshot",
        f"- Population: {source_value(row, 'population')}",
        f"- Diabetes prevalence: {source_value(row, 'diabetes_rate')}%",
        f"- Obesity prevalence: {source_value(row, 'obesity_rate')}%",
        f"- High blood pressure prevalence: {source_value(row, 'high_blood_pressure_rate')}%",
        f"- Food Access Gap score: {source_value(row, 'score_food_access_gap_score')}/100",
        f"- Nutrition-Health Burden score: {source_value(row, 'score_nutrition_health_burden_score')}/100",
        f"- Food Sovereignty prototype score: {source_value(row, 'score_food_sovereignty_score')}/100",
        f"- Data completeness: {source_value(row, 'data_completeness_score')}%",
        "",
        "## Priority interpretation",
        "- Scores are percentiles within Miami-Dade tracts; they are comparative planning signals, not validated policy targets.",
        "- Missing inputs are shown as N/A and are never treated as zero.",
    ]
    burden = number(row.get("score_nutrition_health_burden_score"))
    access = number(row.get("score_food_access_gap_score"))
    production = number(row.get("score_production_opportunity_score"))
    if burden is not None and burden >= 60:
        lines.append("- Elevated nutrition-health burden supports prioritizing healthy-food access and chronic-disease prevention partners.")
    if access is not None and access >= 60:
        lines.append("- Elevated access-gap score supports prioritizing retail access, mobile market, transit-aware distribution, or SNAP access interventions.")
    if production is not None and production >= 50:
        lines.append("- Production opportunity is comparatively strong; evaluate community garden, greenhouse, hydroponic, or local aggregation pilots.")
    lines += [
        "",
        "## Phased action plan",
        "### Phase 1 — Validate and convene",
        "- Confirm missing Census and food-access inputs with local partners before funding decisions.",
        "- Convene residents, food councils, public health, transit, and economic-development stakeholders.",
        "### Phase 2 — Pilot",
        "- Select one intervention site using the evidence panel, community input, land feasibility, and operator capacity.",
        "- Define baseline metrics: households reached, healthy-food outlets engaged, participation, affordability, and health-resource referrals.",
        "### Phase 3 — Measure and scale",
        "- Publish quarterly outcome and equity metrics.",
        "- Scale only after validating demand, operations, and community benefit.",
        "",
        "## Data gaps to close",
        "- Census income, poverty, vehicle, and internet inputs are missing in this demo extract.",
        "- Production-opportunity scoring is currently a proxy and needs land-use, zoning, water, and site-suitability inputs.",
        "- County-level resilience inputs must be replaced with tract-specific hazard exposure where available.",
    ]
    return "\n".join(lines)


@app.post("/api/plan")
def plan(req: PlanRequest) -> dict[str, Any]:
    row = ROW_BY_ID.get(str(req.geography_id))
    if not row:
        raise HTTPException(status_code=404, detail="Geography not found")
    markdown = render_plan(row, req)
    return {
        "markdown": markdown,
        "provider": "template_fallback",
        "model": None,
        "label": "Deterministic evidence renderer — not Gemma output",
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{path:path}")
    def frontend(path: str = "") -> FileResponse:
        target = FRONTEND_DIST / path
        if path and target.exists() and target.is_file():
            return FileResponse(target)
        return FileResponse(FRONTEND_DIST / "index.html")
