"""NourishOS scoring pipeline: normalizes raw indicators into 0-100 derived
signals and the prototype Food Sovereignty Score.

Methodology version: prototype.v0.1 (see config/indicator_weights.yaml).
- Percentile normalization within the active geography (Miami-Dade tracts).
- Missing values stay null and propagate as N/A into derived scores; nothing
  is silently imputed to zero.
- Scores are a prototype composite, not a validated policy index.

Usage:
  python scripts/score_indicators.py --county 12086
"""
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "indicator_weights.yaml"
SAMPLE = ROOT / "data" / "sample"
PROCESSED = ROOT / "data" / "processed"

METHODOLOGY_VERSION = "prototype.v0.1"

# indicator_id -> (column, label, unit, year, source_id, direction, confidence, is_estimate)
# direction: higher_need | higher_capacity
INDICATORS = [
    ("population", "Population", "count", "2025", "cdc_places_2025", "context", "high", False),
    ("median_income", "Median household income", "dollars", "2019-2023", "census_acs_2023", "higher_capacity", "high", False),
    ("poverty_rate", "Poverty rate", "percent", "2019-2023", "census_acs_2023", "higher_need", "high", False),
    ("no_vehicle_rate", "Households without a vehicle", "percent", "2019-2023", "census_acs_2023", "higher_need", "high", False),
    ("no_internet_rate", "Households without internet", "percent", "2019-2023", "census_acs_2023", "higher_need", "high", False),
    ("diabetes_rate", "Diabetes prevalence", "percent", "2025", "cdc_places_2025", "higher_need", "medium", True),
    ("obesity_rate", "Obesity prevalence", "percent", "2025", "cdc_places_2025", "higher_need", "medium", True),
    ("high_blood_pressure_rate", "High blood pressure prevalence", "percent", "2025", "cdc_places_2025", "higher_need", "medium", True),
    ("poor_physical_health_rate", "Poor physical health", "percent", "2025", "cdc_places_2025", "higher_need", "medium", True),
    ("food_insecurity_social_need_rate", "Food insecurity (social-need measure)", "percent", "2025", "cdc_places_2025", "higher_need", "medium", True),
    ("snap_participation_rate", "SNAP participation (social-need measure)", "percent", "2025", "cdc_places_2025", "higher_need", "medium", True),
    ("disability_rate", "Disability prevalence", "percent", "2025", "cdc_places_2025", "higher_need", "medium", True),
    ("low_income_low_access_flag", "Low-income/low-access tract flag (SRAM)", "flag 0/1", "2025", "usda_sram_2025", "higher_need", "high", False),
    ("low_income_low_access_share", "Low-income population share beyond food access threshold (SRAM)", "percent", "2025", "usda_sram_2025", "higher_need", "high", False),
    ("low_access_population", "Population in low-access area", "count", "2025", "usda_sram_2025", "higher_need", "high", False),
    ("nri_risk_score", "FEMA NRI tract risk score", "index", "2024", "fema_nri_tracts", "higher_need", "high", False),
    ("nri_social_vulnerability_score", "FEMA NRI social vulnerability", "index", "2024", "fema_nri_tracts", "higher_need", "high", False),
    ("nri_community_resilience_score", "FEMA NRI community resilience", "index", "2024", "fema_nri_tracts", "higher_capacity", "high", False),
]

# Derived score inputs: score_id -> {input: direction_needed}
DERIVED = {
    "food_access_gap_score": {
        "interpretation": "higher means worse access / higher need",
        "inputs": {
            "no_vehicle_rate": "need",
            "poverty_rate": "need",
            "low_income_low_access_flag": "need",
            "low_income_low_access_share": "need",
            "low_access_population": "need",
            "snap_participation_rate": "need",
        },
    },
    "affordability_need_score": {
        "interpretation": "higher means greater economic need",
        "inputs": {
            "poverty_rate": "need",
            "median_income": "capacity",  # inverted: lower income = higher need
            "snap_participation_rate": "need",
            "food_insecurity_social_need_rate": "need",
        },
    },
    "nutrition_health_burden_score": {
        "interpretation": "higher means greater diet-sensitive health burden",
        "inputs": {
            "diabetes_rate": "need",
            "obesity_rate": "need",
            "high_blood_pressure_rate": "need",
            "poor_physical_health_rate": "need",
        },
    },
    "production_opportunity_score": {
        "interpretation": "higher means stronger local production opportunity",
        "inputs": {
            "population": "need",  # proxy: local market size; real land-use inputs planned post-hackathon
        },
    },
    "resilience_risk_score": {
        "interpretation": "higher means greater hazard risk (FEMA NRI tract-level)",
        "inputs": {
            "nri_risk_score": "need",
            "nri_social_vulnerability_score": "need",
            "nri_community_resilience_score": "capacity",  # lower resilience = higher risk
        },
    },
}


def _percentile(values, x):
    """Percentile rank of x among non-null values, 0-100."""
    vals = sorted(v for v in values if v is not None)
    if not vals or x is None:
        return None
    below = sum(1 for v in vals if v < x)
    equal = sum(1 for v in vals if v == x)
    if len(vals) == 1:
        return 50.0
    return 100.0 * (below + 0.5 * equal) / len(vals)


def derive_score(row, inputs, percentiles):
    """Average the required input percentiles, honoring direction. Returns None
    unless at least half of the available inputs are present; missing inputs
    are excluded from the mean and reported, never treated as zero."""
    parts, missing = [], []
    for ind, need_dir in inputs.items():
        pct = percentiles.get(ind)
        if pct is None:
            missing.append(ind)
            continue
        value = pct if need_dir == "need" else 100.0 - pct
        parts.append(value)
    if not parts or len(parts) < max(1, (len(inputs) + 1) // 2):
        return None, missing
    return round(sum(parts) / len(parts), 1), missing


def food_sovereignty_score(scores, weights):
    """Weighted composite, re-normalized over available components."""
    mapping = {
        "access_capacity": ("food_access_gap_score", True),
        "affordability_security": ("affordability_need_score", True),
        "health_environment": ("nutrition_health_burden_score", True),
        "production_opportunity": ("production_opportunity_score", False),
        "distribution_infrastructure": (None, False),
        "resilience_capacity": ("resilience_risk_score", True),
    }
    available = []
    for key, (score_id, invert) in mapping.items():
        if score_id is not None and scores.get(score_id) is not None:
            available.append((key, score_id, invert, weights[key]))
    wsum = sum(item[3] for item in available)
    if wsum == 0:
        return None, {}
    total = 0.0
    used = {}
    for key, score_id, invert, w in available:
        v = scores[score_id]
        if invert:
            v = 100.0 - v
        total += w * v
        used[key] = round(w / wsum, 3)
    return round(total / wsum, 1), used


def intervention_priority(scores):
    need_ids = ["food_access_gap_score", "affordability_need_score",
                "nutrition_health_burden_score"]
    need_vals = [scores[s] for s in need_ids if scores.get(s) is not None]
    if not need_vals:
        return None
    need = sum(need_vals) / len(need_vals)
    # MVP proxy: feasibility/impact/equity are need-linked until local
    # feasibility data exists; documented in the methodology note.
    return round(0.40 * need + 0.20 * need + 0.25 * need + 0.15 * need, 1)


def score_rows(rows, weights_cfg):
    raw_matrix = {ind[0]: [] for ind in INDICATORS}
    for r in rows:
        for ind in INDICATORS:
            col = ind[0]
            raw_matrix[col].append(r.get(col))
    percentiles = {}
    for ind in INDICATORS:
        col, direction = ind[0], ind[5]
        used_in_derived = any(col in spec["inputs"] for spec in DERIVED.values())
        if direction == "context" and not used_in_derived:
            continue
        pcts = {id(r): _percentile(raw_matrix[col], r.get(col)) for r in rows}
        percentiles[col] = pcts

    out_rows = []
    for r in rows:
        norm = {col: percentiles[col].get(id(r)) for col in percentiles}
        row = dict(r)
        for col in norm:
            row[f"norm_{col}"] = norm[col]
        scores, all_missing = {}, {}
        for score_id, spec in DERIVED.items():
            s, missing = derive_score(r, spec["inputs"], {k: norm.get(k) for k in spec["inputs"]})
            scores[score_id] = s
            if missing:
                all_missing[score_id] = missing
        fss, used = food_sovereignty_score(scores, weights_cfg["food_sovereignty_score"])
        scores["food_sovereignty_score"] = fss
        scores["intervention_priority_score"] = intervention_priority(scores)
        row.update({f"score_{k}": v for k, v in scores.items()})
        row["missing_components"] = json.dumps(all_missing) if all_missing else ""
        row["score_methodology_version"] = METHODOLOGY_VERSION
        row["score_generated_at"] = datetime.now(timezone.utc).isoformat()
        expected = len(INDICATORS) - 1  # context field not required
        present = sum(1 for ind in INDICATORS if ind[0] != "population" and r.get(ind[0]) is not None)
        row["data_completeness_score"] = round(100.0 * present / expected, 1)
        out_rows.append(row)
    return out_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--geography", default="florida")
    ap.add_argument("--county", default="12086")
    args = ap.parse_args()

    weights_cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    in_csv = SAMPLE / "florida_miami_dade_extract.csv"
    with open(in_csv, encoding="utf-8") as fh:
        rows = [dict(r) for r in csv.DictReader(fh)]
    # type conversion: keep GEOIDs as strings; numbers as float or None
    num_cols = [i[0] for i in INDICATORS] + [
        "hurricane_risk_score", "flood_risk_score", "heat_risk_score",
        "social_vulnerability_score", "community_resilience_score"]
    for r in rows:
        r["geography_id"] = str(r["geography_id"])  # preserve leading zeros
        for c in num_cols:
            v = r.get(c)
            try:
                r[c] = float(v) if v not in (None, "") else None
            except (TypeError, ValueError):
                r[c] = None

    out_rows = score_rows(rows, weights_cfg)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    out_csv = PROCESSED / "tract_scores.csv"
    fieldnames = []
    for r in out_rows:
        for k in r:
            if k not in fieldnames:
                fieldnames.append(k)
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(out_rows)
    print(f"[score] wrote {out_csv} ({len(out_rows)} tracts) methodology={METHODOLOGY_VERSION}")


if __name__ == "__main__":
    main()
