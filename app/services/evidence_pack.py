"""Evidence-pack builder (nourishos.evidence.v1, per docs/specs/data-contract.md)."""
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "indicator_weights.yaml"

LABELS = {
    "population": ("Population", "count"),
    "median_income": ("Median household income", "dollars"),
    "poverty_rate": ("Poverty rate", "percent"),
    "no_vehicle_rate": ("Households without a vehicle", "percent"),
    "no_internet_rate": ("Households without internet", "percent"),
    "diabetes_rate": ("Diabetes prevalence", "percent"),
    "obesity_rate": ("Obesity prevalence", "percent"),
    "high_blood_pressure_rate": ("High blood pressure prevalence", "percent"),
    "poor_physical_health_rate": ("Poor physical health", "percent"),
    "food_insecurity_social_need_rate": ("Food insecurity (social-need measure)", "percent"),
    "snap_participation_rate": ("SNAP participation (social-need measure)", "percent"),
    "disability_rate": ("Disability prevalence", "percent"),
    "low_income_low_access_flag": ("Low-income/low-access tract (USDA SRAM)", "flag 0/1"),
    "low_access_population": ("Population in low-access area", "count"),
    "low_income_low_access_share": ("Low-income low-access population share", "percent"),
    "nri_risk_score": ("FEMA NRI tract risk score", "index"),
    "nri_social_vulnerability_score": ("FEMA NRI social vulnerability", "index"),
    "nri_community_resilience_score": ("FEMA NRI community resilience", "index"),
}

VINTAGE = {
    "census_acs_2023": "2019-2023 ACS 5-year",
    "cdc_places_2025": "2025 PLACES release (model-based)",
    "usda_sram_2025": "2025 SRAM release",
    "fema_nri_tracts": "NRI 2024 release",
}

SCORE_INTERP = {
    "food_access_gap_score": "higher means worse access",
    "affordability_need_score": "higher means greater economic need",
    "nutrition_health_burden_score": "higher means greater health burden",
    "production_opportunity_score": "higher means stronger production opportunity",
    "resilience_risk_score": "higher means greater risk",
    "food_sovereignty_score": "higher means stronger capacity (prototype)",
    "intervention_priority_score": "higher means higher priority (prototype)",
}


def build_evidence_pack(row, registry=None):
    """row: one scored tract dict (strings from CSV); registry: source registry list."""
    weights = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))

    indicators, missing = [], []
    for key, (label, unit) in LABELS.items():
        raw = row.get(key)
        raw_v = _f(raw)
        norm_v = _f(row.get(f"norm_{key}"))
        if raw_v is None and norm_v is None:
            missing.append({"id": key, "label": label, "status": "not available for this geography"})
            continue
        indicators.append({
            "id": key,
            "label": label,
            "raw_value": raw_v if raw_v is not None else "N/A",
            "unit": unit,
            "year": _vintage_year(row, key),
            "normalized_value": norm_v if norm_v is not None else "N/A",
            "direction": "higher_need" if key != "median_income" and key != "population" else "context",
            "source_id": _source_of(key),
            "confidence": "high" if _source_of(key) != "cdc_places_2025" else "medium",
        })

    derived_scores = {}
    for score_id, interp in SCORE_INTERP.items():
        v = _f(row.get(f"score_{score_id}"))
        item = {"value": v if v is not None else "N/A", "interpretation": interp}
        canonical = score_id[:-6] if score_id.endswith("_score") else score_id
        derived_scores[canonical] = item
        derived_scores[score_id] = item  # backward-compatible alias

    county_context = [k for k in ("nri_risk_score", "nri_social_vulnerability_score",
                                  "nri_community_resilience_score")
                      if row.get(k) not in (None, "")]
    caveats = [
        "Composite scores use prototype percentile methodology and are not validated for policy use.",
        "CDC PLACES measures are model-based small-area estimates, not census measurements.",
    ]
    if county_context:
        caveats.append("Hazard/resilience measures come from FEMA's National Risk Index (tract-level risk scores).")

    return {
        "schema_version": "nourishos.evidence.v1",
        "geography": {
            "id": str(row.get("geography_id")),
            "level": "tract",
            "name": row.get("name", ""),
            "state": "FL",
            "county": "Miami-Dade",
        },
        "methodology": {
            "version": row.get("score_methodology_version", "prototype.v0.1"),
            "weights": weights["food_sovereignty_score"],
            "normalized_scale": "0-100 percentile within Miami-Dade tracts",
            "disclaimer": "Prototype composite methodology; not yet validated for policy use.",
        },
        "indicators": indicators,
        "derived_scores": derived_scores,
        "sources": registry or [],
        "missing_data": missing,
        "caveats": caveats,
        "data_completeness_score": _f(row.get("data_completeness_score")),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def _f(v):
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _source_of(key):
    if key in ("median_income", "poverty_rate", "no_vehicle_rate", "no_internet_rate"):
        return "census_acs_2023"
    if key == "population":
        return "cdc_places_2025"  # ACS requires an API key; MVP uses PLACES tract population
    if key.startswith("low_"):
        return "usda_sram_2025"
    if key.startswith("nri_"):
        return "fema_nri_tracts"
    return "cdc_places_2025"


def _vintage_year(row, key):
    src = _source_of(key)
    if src == "census_acs_2023":
        return "2019-2023"
    if src == "usda_sram_2025":
        return "2025"
    if src == "fema_nri_tracts":
        return "NRI 2024 release"
    return "2025 release"
