"""County demo scoring; strict null propagation and config-driven weights."""
import math
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = yaml.safe_load((ROOT / "config/indicator_weights.yaml").read_text(encoding="utf-8"))
DERIVED = {
    "food_access_gap_score": {"label": "Food Access Gap", "direction": "higher means worse access", "inputs": {"low_income_low_access_rate": False, "no_vehicle_low_access_rate": False}, "caveat": "2019 access measures; not current travel times."},
    "affordability_need_score": {"label": "Affordability & Need", "direction": "higher means greater economic need", "inputs": {"poverty_rate": False, "median_income": True}, "caveat": "2021 socioeconomic estimates; not household food insecurity."},
    "nutrition_health_burden_score": {"label": "Nutrition-Health Burden", "direction": "higher means greater burden", "inputs": {"diabetes_rate": False, "obesity_rate": False, "high_blood_pressure_rate": False}, "caveat": "2023 model-based adult crude prevalence; association, not causation."},
    "production_opportunity_score": {"label": "Production Opportunity", "direction": "higher means stronger existing production assets", "inputs": {"direct_sales_farm_count": False, "vegetable_farm_count": False}, "caveat": "2017 farm counts proxy existing assets, not land suitability or project feasibility. Counts favor larger counties."},
    "distribution_capacity_score": {"label": "Distribution Capacity", "direction": "higher means stronger retail capacity proxy", "inputs": {"grocery_stores_per_1k": False, "snap_retailers_per_1k": False}, "caveat": "2020 grocery and 2023 SNAP density proxy retail capacity, not cold storage or logistics."},
    "resilience_risk_score": {"label": "Resilience Risk · social/access proxy", "direction": "higher means greater social/access risk", "inputs": {"poverty_rate": False, "no_vehicle_low_access_rate": False}, "caveat": "Social/access vulnerability proxy ONLY. FEMA hazards, redundancy, and emergency capacity are missing."},
}
COMPONENTS = {
    "access_capacity": ("food_access_gap_score", True),
    "affordability_security": ("affordability_need_score", True),
    "health_environment": ("nutrition_health_burden_score", True),
    "production_opportunity": ("production_opportunity_score", False),
    "distribution_infrastructure": ("distribution_capacity_score", False),
    "resilience_capacity": ("resilience_risk_score", True),
}


def present(value):
    return isinstance(value, (int, float)) and math.isfinite(value)


def percentile(values, value):
    valid = [v for v in values if present(v)]
    if not present(value) or len(valid) < 2:
        return None
    below = sum(v < value for v in valid)
    equal = sum(v == value for v in valid)
    return 100.0 * (below + (equal - 1) / 2) / (len(valid) - 1)


def composite(scores, weights=None):
    weights = weights or CONFIG["food_sovereignty_score"]
    if set(weights) != set(COMPONENTS) or not math.isclose(sum(weights.values()), 1.0) or any(w < 0 for w in weights.values()):
        raise ValueError("Composite weights must match configured components and sum to one")
    parts = {}
    for component, (key, invert) in COMPONENTS.items():
        value = scores.get(key)
        parts[component] = {"weight": weights[component], "capacity_value": (100 - value if invert else value) if present(value) else None}
    if any(part["capacity_value"] is None for part in parts.values()):
        return None, parts
    return round(sum(part["weight"] * part["capacity_value"] for part in parts.values()), 2), parts


def score_rows(rows):
    fields = set().union(*(spec["inputs"] for spec in DERIVED.values()))
    matrix = {key: [row.get(key) for row in rows] for key in fields}
    output = []
    for original in rows:
        row = dict(original)
        normalized = {key: percentile(matrix[key], row.get(key)) for key in fields}
        scores, missing = {}, {}
        for key, spec in DERIVED.items():
            gaps = [field for field in spec["inputs"] if normalized[field] is None]
            missing[key] = gaps
            scores[key] = None if gaps else round(sum(100 - normalized[field] if invert else normalized[field] for field, invert in spec["inputs"].items()) / len(spec["inputs"]), 2)
        scores["food_sovereignty_score"], breakdown = composite(scores)
        row.update(scores)
        row.update({"normalized": normalized, "missing_components": missing, "weight_breakdown": breakdown, "score_methodology_version": CONFIG["methodology_version"], "data_completeness_score": round(100 * sum(present(row.get(key)) for key in fields) / len(fields), 2)})
        output.append(row)
    return output
