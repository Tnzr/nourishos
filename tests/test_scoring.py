"""Scoring pipeline tests: normalization, direction handling, missing data."""
import csv
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.score_indicators import (  # noqa: E402
    _percentile, derive_score, food_sovereignty_score, intervention_priority, score_rows)


def _weights():
    return yaml.safe_load((ROOT / "config" / "indicator_weights.yaml").read_text(encoding="utf-8"))


def test_percentile_basics():
    vals = [10, 20, 30, 40]
    assert _percentile(vals, 10) == pytest.approx(12.5)
    assert _percentile(vals, 40) == pytest.approx(87.5)
    assert _percentile(vals, None) is None
    assert _percentile([], 5) is None


def test_missing_values_are_not_zero():
    """A row with null inputs must produce null scores, never 0."""
    rows = [
        {"geography_id": "12086000100", "poverty_rate": 10, "no_vehicle_rate": 5,
         "low_income_low_access_flag": 1, "low_access_population": 100, "snap_participation_rate": 20},
        {"geography_id": "12086000200", "poverty_rate": None, "no_vehicle_rate": None,
         "low_income_low_access_flag": None, "low_access_population": None, "snap_participation_rate": None},
    ]
    out = score_rows(rows, _weights())
    gap = out[1]["score_food_access_gap_score"]
    assert gap is None
    assert out[1]["data_completeness_score"] == 0


def test_higher_income_lower_affordability_need():
    rows = [
        {"geography_id": "A", "poverty_rate": 5, "median_income": 80000,
         "snap_participation_rate": 5, "food_insecurity_social_need_rate": 5},
        {"geography_id": "B", "poverty_rate": 40, "median_income": 25000,
         "snap_participation_rate": 40, "food_insecurity_social_need_rate": 40},
    ]
    out = score_rows(rows, _weights())
    a, b = out[0]["score_affordability_need_score"], out[1]["score_affordability_need_score"]
    assert a is not None and b is not None
    assert b > a  # poorer tract scores higher need


def test_weights_sum_to_one():
    w = _weights()
    assert abs(sum(w["food_sovereignty_score"].values()) - 1.0) < 1e-9


def test_fss_reweights_over_available_components():
    scores = {"food_access_gap_score": 80, "affordability_need_score": None,
              "nutrition_health_burden_score": 60, "production_opportunity_score": 50,
              "resilience_risk_score": None}
    fss, used = food_sovereignty_score(scores, _weights()["food_sovereignty_score"])
    assert fss is not None
    assert abs(sum(used.values()) - 1.0) < 0.01


def test_intervention_priority_none_when_all_missing():
    assert intervention_priority({}) is None
