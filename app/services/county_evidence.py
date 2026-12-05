"""JSON-safe county evidence pack with explicit source and proxy caveats."""
from datetime import datetime, timezone
from app.services.county_scoring import CONFIG, DERIVED

GAPS = ["FEMA hazard exposure and emergency continuity capacity", "Current food insecurity and food prices", "Land suitability, water and project feasibility", "Cold storage, food hubs and distribution redundancy", "Community governance, cultural suitability and resident priorities"]


def build_evidence_pack(row, dataset):
    indicators = [{"id": key, **meta, "raw_value": row.get(key), "normalized_value": row["normalized"].get(key), "direction": "context" if key == "population" else "higher_capacity" if key in {"median_income", "snap_retailer_count", "snap_retailers_per_1k", "grocery_stores_per_1k", "farmers_market_count", "farmers_markets_per_1k", "direct_sales_farm_count", "vegetable_farm_count"} else "higher_need"} for key, meta in dataset["metadata"].items()]
    derived = {key.removesuffix("_score"): {"value": row[key], "interpretation": spec["direction"], "inputs": list(spec["inputs"]), "caveat": spec["caveat"], "missing_inputs": row["missing_components"][key]} for key, spec in DERIVED.items()}
    derived["food_sovereignty"] = {"value": row["food_sovereignty_score"], "interpretation": "higher means stronger prototype capacity", "weight_breakdown": row["weight_breakdown"], "caveat": "Historical production/retail and social/access resilience proxies; not a full sovereignty assessment."}
    return {
        "schema_version": "nourishos.evidence.v1",
        "geography": {"id": row["geography_id"], "level": "county", "name": row["name"], "state": "FL", "state_fips": "12", "county": row["name"], "county_fips": row["county_fips"]},
        "runtime": {"data_mode": "public_source_fixture", "snowflake_live": False, "fixture_retrieved_at": dataset["manifest"]["retrieved_at"]},
        "methodology": {"version": CONFIG["methodology_version"], "normalized_scale": "0-100 percentile", "reference_population": "All Florida counties in bundled extract", "reference_count": len(dataset["rows"]), "normalization": "Midrank: 100 * (below + (ties - 1)/2) / (n - 1); fewer than two values -> null; all ties -> 50.", "missing_data_policy": "Strict null propagation; every required input and composite component must be present. No reweighting.", "weights": CONFIG["food_sovereignty_score"], "disclaimer": "Prototype composite; not validated for policy use. Associations are not causal effects."},
        "indicators": indicators, "derived_scores": derived,
        "assets": ["production_opportunity", "distribution_capacity"],
        "needs": ["food_access_gap", "affordability_need", "nutrition_health_burden", "resilience_risk"],
        "sources": dataset["sources"],
        "missing_data": GAPS + [item["id"] for item in indicators if item["raw_value"] is None],
        "data_quality": {"completeness_percent": row["data_completeness_score"], "note": "Completeness covers configured proxy inputs, not all desired evidence. Historical vintages differ; verify locally."},
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
