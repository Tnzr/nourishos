"""Backend API smoke tests: demo-mode honesty, evidence schema, plan labels."""
import html
import re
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
    assert body["flyer"]["qr_target_url"].endswith("/api/campaigns/12086011408/scan")
    assert "utm_campaign=food_sovereignty_12086011408" in body["campaign"]["qr_target_url"]
    assert body["campaign"]["qr_target_type"] == "native_intake"


def test_outreach_flyer_svg_contains_qr_and_evidence_note():
    r = client.get("/api/outreach/12086011408/flyer.svg")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("image/svg+xml")
    assert "NOURISHOS COMMUNITY ACTION" in r.text
    assert "Human review required" in r.text
    assert "Or open:" in r.text
    assert "view=intake" in r.text


def test_outreach_flyer_prints_complete_long_fallback_url(monkeypatch):
    base = "https://nourishos-community-pilot.example-with-a-long-hostname.org"
    expected = f"{base}/?view=intake&geoid=12086011408"
    monkeypatch.setenv("PUBLIC_APP_BASE_URL", base)
    r = client.get("/api/outreach/12086011408/flyer.svg")
    assert r.status_code == 200
    plain = html.unescape(re.sub(r"<[^>]+>", "", r.text))
    compact = re.sub(r"\s+", "", plain)
    assert expected in compact
    assert "…" not in compact[compact.index(expected):compact.index(expected) + len(expected)]



def test_localized_flyer_variants_carry_language_into_intake_links():
    checks = {
        "es": ["xml:lang=\"es\"", "ACCIÓN COMUNITARIA NOURISHOS", "Piloto recomendado", "lang=es"],
        "ht": ["xml:lang=\"ht\"", "AKSYON KOMINOTÈ NOURISHOS", "Pilòt yo rekòmande", "lang=ht"],
    }
    for lang, expected_parts in checks.items():
        r = client.get(f"/api/outreach/12086011408/flyer.svg?lang={lang}")
        assert r.status_code == 200
        for expected in expected_parts:
            assert expected in r.text
        assert "…" not in re.sub(r"<[^>]+>", "", r.text)

    unsupported = client.get("/api/outreach/12086011408/flyer.svg?lang=fr")
    assert unsupported.status_code == 200
    assert 'xml:lang="en"' in unsupported.text


def test_scan_redirect_propagates_supported_language():
    r = client.get("/api/campaigns/12086011408/scan?lang=ht", follow_redirects=False)
    assert r.status_code == 307
    assert "lang=ht" in r.headers["location"]

    r = client.get("/api/campaigns/12086011408/scan?lang=fr", follow_redirects=False)
    assert r.status_code == 307
    assert "lang=fr" not in r.headers["location"]



def test_scan_redirect_does_not_add_language_to_google_forms_target(monkeypatch):
    monkeypatch.setenv("GOOGLE_FORMS_INTAKE_URL", "https://forms.example.test/prefill")
    monkeypatch.setenv("CAMPAIGN_QR_TARGET", "google_form")
    r = client.get("/api/campaigns/12086011408/scan?lang=es", follow_redirects=False)
    assert r.status_code == 307
    assert r.headers["location"].startswith("https://forms.example.test/prefill")
    assert "lang=es" not in r.headers["location"]


def test_outreach_packet_exposes_localized_flyer_links_and_translation_boundary():
    body = client.get("/api/outreach/12086011408").json()
    assert body["flyer"]["localized_svg_urls"]["es"].endswith("flyer.svg?lang=es")
    assert body["flyer"]["localized_svg_urls"]["ht"].endswith("flyer.svg?lang=ht")
    assert {option["id"] for option in body["flyer"]["language_options"]} == {"en", "es", "ht"}
    assert "native-speaker/community review" in body["flyer"]["translation_boundary"]
    assert body["investment_thesis"]["poverty_rate"] is not None
    assert body["investment_thesis"]["median_income"] is not None


def test_campaign_links_default_to_native_intake_with_utm():
    r = client.get("/api/campaigns/12086011408")
    assert r.status_code == 200
    body = r.json()
    assert body["schema_version"] == "nourishos.campaign_links.v1"
    assert body["qr_target_type"] == "native_intake"
    assert "view=intake" in body["qr_target_url"]
    assert "geoid=12086011408" in body["qr_target_url"]
    assert "utm_source=nourishos" in body["qr_target_url"]
    assert "utm_medium=qr" in body["qr_target_url"]
    assert "utm_campaign=food_sovereignty_12086011408" in body["qr_target_url"]
    assert body["scan_tracking_url"].endswith("/api/campaigns/12086011408/scan")
    assert body["human_readable_fallback_url"].endswith("/?view=intake&geoid=12086011408")
    assert "utm_" not in body["human_readable_fallback_url"]


def test_scan_tracking_uses_api_origin_when_frontend_is_static(monkeypatch):
    monkeypatch.setenv("PUBLIC_APP_BASE_URL", "https://nourishos.example.com")
    monkeypatch.delenv("PUBLIC_API_BASE_URL", raising=False)
    body = client.get("/api/campaigns/12086011408").json()
    assert body["native_intake_url"].startswith("https://nourishos.example.com/")
    assert body["scan_tracking_url"].startswith("http://testserver/api/campaigns/12086011408/scan")

    monkeypatch.setenv("PUBLIC_API_BASE_URL", "https://api.example.com")
    body = client.get("/api/campaigns/12086011408").json()
    assert body["scan_tracking_url"] == "https://api.example.com/api/campaigns/12086011408/scan"


def test_campaign_scan_redirect_records_minimal_event(monkeypatch, tmp_path):
    monkeypatch.setenv("CAMPAIGN_EVENTS_PATH", str(tmp_path / "events.jsonl"))
    monkeypatch.delenv("CAMPAIGN_EVENTS_DATABASE_URL", raising=False)
    r = client.get("/api/campaigns/12086011408/scan", follow_redirects=False)
    assert r.status_code == 307
    assert "view=intake" in r.headers["location"]
    text = (tmp_path / "events.jsonl").read_text()
    assert "qr_scan" in text
    assert "food_sovereignty_12086011408" in text
    assert "user_agent" not in text
    assert "referrer" not in text
    assert (tmp_path / "events.jsonl").stat().st_mode & 0o777 == 0o600

    analytics = client.get("/api/campaigns/12086011408/analytics")
    assert analytics.status_code == 200
    body = analytics.json()
    assert body["scan_events_total"] == 1
    assert body["scan_events_by_target"]["native_intake"] == 1
    assert body["scan_to_intake_conversion_rate_pct"] is None


def test_campaign_scan_defers_analytics_persistence(monkeypatch, tmp_path):
    monkeypatch.setenv("CAMPAIGN_EVENTS_PATH", str(tmp_path / "events.jsonl"))
    monkeypatch.delenv("CAMPAIGN_EVENTS_DATABASE_URL", raising=False)

    import time
    from types import SimpleNamespace
    import backend.main as backend_module

    calls = []
    def slow_append(*args, **kwargs):
        calls.append((args, kwargs))
        time.sleep(1)

    monkeypatch.setattr(backend_module, "append_campaign_event", slow_append)
    request = SimpleNamespace(base_url="http://testserver/", client=SimpleNamespace(host="defer-scan-test"))
    started = time.monotonic()
    response = backend_module.campaign_scan_redirect("12086011408", request)
    elapsed = time.monotonic() - started

    assert response.status_code == 307
    assert elapsed < 0.5
    assert calls == []
    assert response.background is not None


def test_campaign_scan_sqlite_database_roundtrip(monkeypatch, tmp_path):
    db_path = tmp_path / "campaign-events.db"
    monkeypatch.setenv("CAMPAIGN_EVENTS_DATABASE_URL", "sqlite:///" + str(db_path))
    monkeypatch.setenv("CAMPAIGN_EVENTS_PATH", str(tmp_path / "events.jsonl"))
    r = client.get("/api/campaigns/12086011408/scan", follow_redirects=False)
    assert r.status_code == 307
    assert not (tmp_path / "events.jsonl").exists()

    import sqlite3
    rows = sqlite3.connect(db_path).execute("SELECT payload FROM nourishos_campaign_events").fetchall()
    assert len(rows) == 1
    payload = rows[0][0]
    assert "qr_scan" in payload
    assert "food_sovereignty_12086011408" in payload
    assert "user_agent" not in payload
    assert "referrer" not in payload

    analytics = client.get("/api/campaigns/12086011408/analytics").json()
    assert analytics["scan_events_total"] == 1
    assert analytics["persistence"]["backend"] == "sql_operational_store"


def test_campaign_analytics_computes_conversion_after_threshold(monkeypatch, tmp_path):
    monkeypatch.setenv("CAMPAIGN_EVENTS_PATH", str(tmp_path / "events.jsonl"))
    monkeypatch.setenv("INTAKE_ACTIVITY_PATH", str(tmp_path / "intake.jsonl"))
    monkeypatch.delenv("CAMPAIGN_EVENTS_DATABASE_URL", raising=False)
    monkeypatch.delenv("INTAKE_DATABASE_URL", raising=False)
    from app.services.campaigns import append_campaign_event, append_intake

    for _ in range(5):
        append_campaign_event("12086011408", "native_intake")
        append_intake(_intake_payload())

    body = client.get("/api/campaigns/12086011408/analytics").json()
    assert body["scan_events_total"] == 5
    assert body["intake_events_total"] == 5
    assert body["scan_to_intake_conversion_rate_pct"] == 100.0
    assert body["intake_by_medium"] == {"qr": 5}


def test_campaign_analytics_excludes_packet_and_google_form_responses(monkeypatch, tmp_path):
    monkeypatch.setenv("CAMPAIGN_EVENTS_PATH", str(tmp_path / "events.jsonl"))
    monkeypatch.setenv("INTAKE_ACTIVITY_PATH", str(tmp_path / "intake.jsonl"))
    monkeypatch.delenv("CAMPAIGN_EVENTS_DATABASE_URL", raising=False)
    monkeypatch.delenv("INTAKE_DATABASE_URL", raising=False)
    from app.services.campaigns import append_campaign_event, append_intake

    payload = _intake_payload()
    payload["campaign"]["utm_medium"] = "outreach_packet"
    for _ in range(5):
        append_campaign_event("12086011408", "google_form")
        append_intake(payload)

    body = client.get("/api/campaigns/12086011408/analytics").json()
    assert body["scan_events_total"] == 5
    assert body["scan_events_by_target"] == {"google_form": 5}
    assert body["intake_events_total"] == 5
    assert body["scan_to_intake_conversion_rate_pct"] is None


def test_campaign_analytics_suppresses_conversion_when_nonqr_cohort_small(monkeypatch, tmp_path):
    monkeypatch.setenv("CAMPAIGN_EVENTS_PATH", str(tmp_path / "events.jsonl"))
    monkeypatch.setenv("INTAKE_ACTIVITY_PATH", str(tmp_path / "intake.jsonl"))
    monkeypatch.delenv("CAMPAIGN_EVENTS_DATABASE_URL", raising=False)
    monkeypatch.delenv("INTAKE_DATABASE_URL", raising=False)
    from app.services.campaigns import append_campaign_event, append_intake

    for _ in range(5):
        append_campaign_event("12086011408", "native_intake")
        append_intake(_intake_payload())
    packet_payload = _intake_payload()
    packet_payload["campaign"]["utm_medium"] = "outreach_packet"
    append_intake(packet_payload)

    body = client.get("/api/campaigns/12086011408/analytics").json()
    assert body["intake_events_total"] == 6
    assert body["scan_to_intake_conversion_rate_pct"] is None


def test_campaign_analytics_reads_sqlite_intake_and_event_stores(monkeypatch, tmp_path):
    monkeypatch.setenv("CAMPAIGN_EVENTS_DATABASE_URL", "sqlite:///" + str(tmp_path / "campaign-events.db"))
    monkeypatch.setenv("INTAKE_DATABASE_URL", "sqlite:///" + str(tmp_path / "community-intake.db"))
    from app.services.campaigns import append_campaign_event, append_intake

    for _ in range(5):
        append_campaign_event("12086011408", "native_intake")
        append_intake(_intake_payload())

    body = client.get("/api/campaigns/12086011408/analytics").json()
    assert body["scan_events_total"] == 5
    assert body["intake_events_total"] == 5
    assert body["scan_to_intake_conversion_rate_pct"] == 100.0
    assert body["persistence"]["backend"] == "sql_operational_store"


def test_campaign_google_form_template(monkeypatch):
    monkeypatch.setenv(
        "GOOGLE_FORMS_INTAKE_URL",
        "https://docs.google.com/forms/d/e/test/viewform?usp=pp_url&entry.1={geoid}&entry.2={utm_campaign}",
    )
    monkeypatch.setenv("CAMPAIGN_QR_TARGET", "google_form")
    r = client.get("/api/campaigns/12086011408")
    assert r.status_code == 200
    body = r.json()
    assert body["qr_target_type"] == "google_form"
    assert "entry.1=12086011408" in body["qr_target_url"]
    assert "entry.2=food_sovereignty_12086011408" in body["qr_target_url"]
    assert body["native_intake_url"] != body["qr_target_url"]


def _intake_payload(**overrides):
    payload = {
        "geography_id": "12086011408",
        "intake_type": "resident_need",
        "language": "en",
        "message": "Residents need a closer affordable produce option.",
        "community_role": "resident",
        "consent_to_use": True,
        "contact_permission": False,
        "campaign": {
            "utm_source": "nourishos",
            "utm_medium": "qr",
            "utm_campaign": "food_sovereignty_12086011408",
        },
    }
    payload.update(overrides)
    return payload


def test_community_intake_roundtrip_and_private_summary(monkeypatch, tmp_path):
    monkeypatch.setenv("INTAKE_ACTIVITY_PATH", str(tmp_path / "intake.jsonl"))
    monkeypatch.delenv("INTAKE_DATABASE_URL", raising=False)
    r = client.post("/api/intake", json=_intake_payload())
    assert r.status_code == 201
    body = r.json()
    assert body["submission"]["review_state"] == "unreviewed"
    assert "message" not in body["submission"]
    assert "contact" not in body["submission"]
    assert body["persistence"]["backend"] == "jsonl_development_fallback"
    assert (tmp_path / "intake.jsonl").stat().st_mode & 0o777 == 0o600

    summary = client.get("/api/intake/summary?geoid=12086011408")
    assert summary.status_code == 200
    data = summary.json()
    assert data["total"] == 1
    assert data["by_type"] == {}
    assert data["small_cell_suppressed"] is True
    assert data["latest_received_date"] is None
    assert data["contains_free_text_or_contact"] is False
    assert "message" not in str(data).lower() or "free-text" in str(data).lower()


def test_intake_summary_hides_dimension_with_any_small_cell(monkeypatch, tmp_path):
    monkeypatch.setenv("INTAKE_ACTIVITY_PATH", str(tmp_path / "intake.jsonl"))
    monkeypatch.delenv("INTAKE_DATABASE_URL", raising=False)
    from app.services.campaigns import append_intake

    for _ in range(5):
        append_intake(_intake_payload())
    append_intake(_intake_payload(intake_type="organizer_interest"))

    data = client.get("/api/intake/summary?geoid=12086011408").json()
    assert data["total"] == 6
    assert data["small_cell_suppressed"] is True
    assert data["by_type"] == {}
    assert data["by_language"] == {"en": 6}


def test_community_intake_contact_requires_permission(monkeypatch, tmp_path):
    monkeypatch.setenv("INTAKE_ACTIVITY_PATH", str(tmp_path / "intake.jsonl"))
    monkeypatch.delenv("INTAKE_DATABASE_URL", raising=False)
    payload = _intake_payload(contact="resident@example.org", contact_permission=False)
    assert client.post("/api/intake", json=payload).status_code == 422

    payload = _intake_payload(contact="resident@example.org", contact_permission=True)
    assert client.post("/api/intake", json=payload).status_code == 201


def test_community_intake_sqlite_database_roundtrip(monkeypatch, tmp_path):
    db_path = tmp_path / "community-intake.db"
    monkeypatch.setenv("INTAKE_ACTIVITY_PATH", str(tmp_path / "intake.jsonl"))
    monkeypatch.setenv("INTAKE_DATABASE_URL", "sqlite:///" + str(db_path))
    pre = client.get("/api/intake/summary?geoid=12086011408").json()
    assert pre["total"] == 0
    r = client.post("/api/intake", json=_intake_payload())
    assert r.status_code == 201
    body = r.json()
    assert body["persistence"]["backend"] == "sql_operational_store"
    assert body["persistence"]["path"] is None
    assert not (tmp_path / "intake.jsonl").exists()

    import sqlite3
    rows = sqlite3.connect(db_path).execute(
        "SELECT record_type, geography_id, payload FROM nourishos_community_intake"
    ).fetchall()
    assert len(rows) == 1
    assert rows[0][0] == "resident_need"
    assert rows[0][1] == "12086011408"
    assert "Residents need a closer affordable produce option" in rows[0][2]

    summary = client.get("/api/intake/summary?geoid=12086011408").json()
    assert summary["total"] == 1
    assert summary["errors"] == []


def test_community_intake_database_failure_fails_closed_without_jsonl(monkeypatch, tmp_path):
    monkeypatch.setenv("INTAKE_ACTIVITY_PATH", str(tmp_path / "intake.jsonl"))
    monkeypatch.setenv("INTAKE_DATABASE_URL", "oracle://example.invalid/db")
    r = client.post("/api/intake", json=_intake_payload())
    assert r.status_code == 503
    assert "Intake store unavailable" in r.json()["detail"]
    assert not (tmp_path / "intake.jsonl").exists()
