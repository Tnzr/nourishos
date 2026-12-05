"""Backend API smoke tests: demo-mode honesty, evidence schema, plan labels."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from backend.main import app  # noqa: E402

client = TestClient(app)


def test_health_labels_demo_mode():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["mode"] == "demo"
    assert "not a live Snowflake session" in body["mode_label"]
    assert len(body["layers"]) >= 4


def test_summary_counts_real_tracts():
    r = client.get("/api/summary")
    assert r.status_code == 200
    body = r.json()
    assert body["tract_count"] > 600
    assert isinstance(body["lila_tracts"], int)
    assert body["lila_tracts"] > 0  # real USDA LILA flags, not zero-filled
    sources = [s["source_id"] for s in body["sources"] if "source_id" in s]
    assert "usda_sram_2025" in sources and "cdc_places_2025" in sources


def test_geojson_properties_flattened():
    r = client.get("/api/geojson")
    assert r.status_code == 200
    fc = r.json()
    assert fc["type"] == "FeatureCollection"
    f = fc["features"][0]
    assert f["properties"]["geography_id"].isdigit()  # string GEOID preserved
    assert "score_food_sovereignty_score" in f["properties"]


def test_geography_evidence_pack():
    geoid = "12086011408"
    r = client.get(f"/api/geography/{geoid}")
    assert r.status_code == 200
    pack = r.json()
    assert pack["schema_version"] == "nourishos.evidence.v1"
    assert pack["geography"]["id"] == geoid
    ids = {i["id"] for i in pack["indicators"]}
    assert "diabetes_rate" in ids  # original visible beside derived
    missing_ids = {m["id"] for m in pack["missing_data"]}
    assert "median_income" in missing_ids  # ACS gap flagged as N/A, not zeroed


def test_geography_404_on_unknown():
    assert client.get("/api/geography/99999000000").status_code == 404


def test_plan_is_labeled_template_fallback():
    r = client.post(
        "/api/plan",
        json={"geography_id": "12086011408", "audience": "community_org", "language": "en"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["meta"]["provider"] == "template_fallback"
    assert "template_fallback" in body["plan_markdown"].lower()
    assert "gemma" in body["plan_markdown"].lower()  # provenance note present


def test_plan_rejects_bad_geoid():
    r = client.post(
        "/api/plan",
        json={"geography_id": "12", "audience": "community_org", "language": "en"},
    )
    assert r.status_code == 422
