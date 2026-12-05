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


def test_all_derived_layers_have_data():
    """Every advertised indicator layer must actually carry values.

    Guards the regression where score_affordability_need_score was null for
    all 706 tracts, so a whole layer rendered uniformly gray and looked like
    a styling bug rather than a missing-data bug.
    """
    fc = client.get("/api/geojson").json()
    props = [f["properties"] for f in fc["features"]]
    n = len(props)
    layers = [k for k in props[0]
              if k.startswith("score_") and k not in ("score_methodology_version", "score_generated_at")]
    thin = {k: sum(1 for p in props if p.get(k) not in (None, "")) for k in layers}
    assert thin, "no score columns found on features"
    for col, filled in thin.items():
        assert filled >= 0.9 * n, f"{col} populated for only {filled}/{n} tracts"


def test_geography_evidence_pack():
    geoid = "12086011408"
    r = client.get(f"/api/geography/{geoid}")
    assert r.status_code == 200
    pack = r.json()
    assert pack["schema_version"] == "nourishos.evidence.v1"
    assert pack["geography"]["id"] == geoid
    ids = {i["id"] for i in pack["indicators"]}
    assert "diabetes_rate" in ids  # original visible beside derived
    assert "median_income" in ids  # ACS socioeconomic data now ingested
    missing_ids = {m["id"] for m in pack["missing_data"]}
    # Still-missing fields stay flagged as N/A, never zero-filled.
    assert "snap_participation_rate" in missing_ids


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


def _is_position(v):
    return (
        isinstance(v, list) and len(v) >= 2
        and isinstance(v[0], (int, float)) and isinstance(v[1], (int, float))
    )


def test_geojson_geometry_is_valid_nested_rings():
    """Regression: bare rings were emitted ([x,y],... instead of [[x,y],...]),
    so MapLibre silently dropped 702 of 706 tracts."""
    fc = client.get("/api/geojson").json()
    assert len(fc["features"]) > 600
    for f in fc["features"]:
        g = f["geometry"]
        gid = f["properties"]["geography_id"]
        if g["type"] == "Polygon":
            polygons = [g["coordinates"]]
        else:
            assert g["type"] == "MultiPolygon", gid
            polygons = g["coordinates"]
        assert polygons, gid
        for polygon in polygons:
            assert polygon, gid
            for ring in polygon:
                assert not _is_position(ring), f"{gid}: ring is a bare position"
                assert len(ring) >= 4, gid
                assert _is_position(ring[0]), gid
                assert ring[0] == ring[-1], f"{gid}: ring not closed"


def test_leads_ranked_and_evidence_bound():
    r = client.get("/api/leads?limit=5")
    assert r.status_code == 200
    body = r.json()
    assert body["leads"], "expected ranked leads"
    assert len(body["leads"]) <= 5
    scores = [lead["lead_score"] for lead in body["leads"]]
    assert scores == sorted(scores, reverse=True)
    assert "prototype" in body["methodology_note"].lower()

    lead = body["leads"][0]
    assert lead["need_index"] is not None and lead["opportunity_index"] is not None
    # The published score must be recomputable from its own components.
    expected = round(0.55 * lead["need_index"] + 0.45 * lead["opportunity_index"], 1)
    assert abs(lead["lead_score"] - expected) <= 0.11
    assert lead["drivers"] and lead["rationale"]


def test_leads_lila_filter_only_returns_lila_tracts():
    r = client.get("/api/leads?limit=50&lila_only=true")
    assert r.status_code == 200
    assert all(lead["low_income_low_access"] for lead in r.json()["leads"])


def test_outreach_packet_is_evidence_bound_and_review_gated():
    r = client.get("/api/outreach/12086011408")
    assert r.status_code == 200
    body = r.json()
    assert body["schema_version"] == "nourishos.outreach.v1"
    assert body["human_review_required"] is True
    assert "does not send outreach" in body["autonomy_boundary"]
    assert body["investment_thesis"]["scenario_comparison"]
    assert body["investment_thesis"]["recommended_scenario"]["capital_cost_label"]
    assert body["targets"] and all(t["verification_required"] for t in body["targets"])
    assert body["petition"]["approval_required_before_submission"] is True
    assert body["flyer"]["qr_target_url"].endswith("?geoid=12086011408&tab=leads")


def test_outreach_flyer_svg_contains_qr_and_evidence_note():
    r = client.get("/api/outreach/12086011408/flyer.svg")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("image/svg+xml")
    assert "NOURISHOS COMMUNITY ACTION" in r.text
    assert "Human review required" in r.text
