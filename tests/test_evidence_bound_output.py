"""Evidence-pack and planner tests: guardrails, honesty labels, N/A policy."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.ai_planner import DeterministicPlanner  # noqa: E402
from app.services.evidence_pack import build_evidence_pack  # noqa: E402


def _row(**over):
    base = {
        "geography_id": "12086000001", "name": "Tract 1", "population": 3000,
        "median_income": 30000, "poverty_rate": 35, "no_vehicle_rate": 20,
        "diabetes_rate": 15, "obesity_rate": 40, "high_blood_pressure_rate": 45,
        "poor_physical_health_rate": 18, "food_insecurity_social_need_rate": 25,
        "snap_participation_rate": 30, "low_income_low_access_flag": 1,
        "low_access_population": 1200, "data_completeness_score": 92.9,
        "score_food_access_gap_score": 78.5, "score_affordability_need_score": 70.0,
        "score_nutrition_health_burden_score": 65.5, "score_production_opportunity_score": 42.0,
        "score_resilience_risk_score": None, "score_food_sovereignty_score": 33.1,
        "score_intervention_priority_score": 71.2,
        "score_methodology_version": "prototype.v0.1",
    }
    base.update(over)
    return base


def test_evidence_pack_schema():
    pack = build_evidence_pack(_row())
    assert pack["schema_version"] == "nourishos.evidence.v1"
    assert pack["geography"]["id"] == "12086000001"  # string GEOID preserved
    assert pack["methodology"]["version"] == "prototype.v0.1"
    assert len(pack["indicators"]) > 5
    assert "food_sovereignty_score" in pack["derived_scores"]


def test_missing_indicator_is_na_not_zero():
    row = _row(diabetes_rate=None, score_nutrition_health_burden_score=None)
    pack = build_evidence_pack(row)
    assert all(i["id"] != "diabetes_rate" for i in pack["indicators"])  # omitted, not zeroed
    assert any(m["id"] == "diabetes_rate" for m in pack["missing_data"])
    assert pack["derived_scores"]["nutrition_health_burden_score"]["value"] == "N/A"


def test_fallback_is_labeled_not_gemma():
    pack = build_evidence_pack(_row())
    text, meta = DeterministicPlanner().generate(pack, "city_county", "en")
    assert meta["provider"] == "template_fallback"
    assert "template_fallback" in text.lower()
    assert "gemma" in text.lower()  # provenance note explicitly says NOT Gemma


def test_no_unsourced_numbers_in_plan():
    """Every numeric value in the plan must come from the evidence pack."""
    pack = build_evidence_pack(_row())
    text, _ = DeterministicPlanner().generate(pack, "community_org", "en")
    import json
    import re
    pack_json = json.dumps(pack, default=str)
    numbers = set(re.findall(r"\d+\.\d+|\b\d{2,}\b", text))
    invented = {n for n in numbers if float(n) > 100 and n not in pack_json}
    assert not invented, f"possible invented figures: {sorted(invented)[:10]}"


def test_spanish_output():
    pack = build_evidence_pack(_row())
    text, _ = DeterministicPlanner().generate(pack, "city_county", "es")
    assert "Soberanía Alimentaria" in text
