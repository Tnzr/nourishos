"""Regression tests for the reproducible SoutheastCon analysis pack."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import scripts.analyze_southeastcon2027 as southeastcon_analysis  # noqa: E402
from scripts.analyze_southeastcon2027 import (  # noqa: E402
    capacity_frame,
    composite_from_capacity,
    recompute_baseline,
    run,
    topk_set,
    validate_against_committed,
)


def test_baseline_recomputes_committed_scores_exactly():
    baseline, scoring, weights = recompute_baseline()
    committed = pd.read_csv(ROOT / "data" / "processed" / "tract_scores.csv", dtype={"geography_id": str})
    assert len(baseline) == 706
    assert baseline["geography_id"].astype(str).is_unique
    for col in ["score_food_access_gap_score", "score_affordability_need_score",
                "score_nutrition_health_burden_score", "score_production_opportunity_score",
                "score_resilience_risk_score", "score_food_sovereignty_score"]:
        merged = baseline[["geography_id", col]].merge(
            committed[["geography_id", col]], on="geography_id", suffixes=("_new", "_old"))
        diff = (pd.to_numeric(merged[f"{col}_new"], errors="coerce") -
                pd.to_numeric(merged[f"{col}_old"], errors="coerce")).abs()
        assert diff.fillna(0).max() <= 1e-9


def test_capacity_composite_reweights_available_components():
    capacity = capacity_frame(recompute_baseline()[0]).head(3)
    weights = {
        "access_capacity": 0.25,
        "affordability_security": 0.2,
        "health_environment": 0.2,
        "production_opportunity": 0.15,
        "distribution_infrastructure": 0.1,
        "resilience_capacity": 0.1,
    }
    values = composite_from_capacity(capacity, weights)
    assert len(values) == 3
    assert values.notna().all()
    assert ((values * 10).round() - values * 10).abs().max() < 1e-8


def test_capacity_composite_matches_published_food_sovereignty_score():
    baseline, _, weights_cfg = recompute_baseline()
    capacity = capacity_frame(baseline)
    values = composite_from_capacity(capacity, weights_cfg["food_sovereignty_score"])
    published = pd.to_numeric(baseline["score_food_sovereignty_score"], errors="coerce")
    assert (values - published).abs().fillna(0).max() <= 1e-9


def test_topk_tie_breaks_are_independent_of_row_order():
    values = np.array([90.0, 80.0, 80.0, 70.0])
    keys = np.array(["tract-d", "tract-c", "tract-b", "tract-a"])
    expected = {"tract-d", "tract-b"}
    assert topk_set(values, 2, keys) == expected
    permutation = [2, 0, 3, 1]
    assert topk_set(values[permutation], 2, keys[permutation]) == expected


def test_validation_rejects_jointly_missing_tract(tmp_path, monkeypatch):
    baseline, _, _ = recompute_baseline()
    committed = pd.read_csv(ROOT / "data" / "processed" / "tract_scores.csv", dtype={"geography_id": str})
    dropped_geoid = str(baseline.iloc[0]["geography_id"])
    recomputed = baseline[baseline["geography_id"].astype(str) != dropped_geoid].copy()
    committed_subset = committed[committed["geography_id"].astype(str) != dropped_geoid].copy()
    committed_path = tmp_path / "tract_scores.csv"
    committed_subset.to_csv(committed_path, index=False)
    monkeypatch.setattr(southeastcon_analysis, "SCORED_CSV", committed_path)

    checks = validate_against_committed(recomputed, geometry_rows=706)
    assert checks["row_count_recomputed"] == 705
    assert checks["row_count_committed"] == 705
    assert checks["passed"] is False


def test_analysis_pack_outputs_validate(tmp_path):
    summary = run(tmp_path, iterations=20)
    assert summary["validation"]["passed"] is True
    assert summary["sensitivity"]["iterations"] == 20
    assert (tmp_path / "provenance_report.md").exists()
    assert (tmp_path / "tract_rank_stability.csv").exists()
    assert (tmp_path / "figures" / "fig_weight_sensitivity.pdf").exists()
    scenarios = pd.read_csv(tmp_path / "deterministic_weight_scenarios.csv")
    assert scenarios.loc[scenarios["scenario"] == "equal_available", "changed_component"].iloc[0] == "multiple"
    tornado = pd.read_csv(tmp_path / "weight_sensitivity_tornado.csv")
    assert len(tornado) == 5
    manifest = json.loads((tmp_path / "run_manifest.json").read_text())
    assert manifest["inputs"]["raw_extract_sha256"]
    assert manifest["sensitivity"]["random_seed"] == 20261225
