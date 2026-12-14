"""Smart roadmap API tests: canonical projection, activity validation and Sentinel."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from backend.main import app  # noqa: E402

client = TestClient(app)


def test_roadmap_projection_shape():
    r = client.get("/api/roadmap")
    assert r.status_code == 200
    body = r.json()
    assert body["schema_version"] == "nourishos.smart_roadmap.v1"
    assert len(body["nodes"]) == 25
    assert len(body["edges"]) == 28
    node = next(n for n in body["nodes"] if n["id"] == "tech-roadmap-system")
    assert "effective_status" in node and "effective_scaffold_pct" in node
    assert node["progress_source"] in {"canonical_yaml", "activity_overlay"}
    assert body["activity"]["persistence"]["mode"] == "jsonl_development_fallback"
    assert body["sentinel"]["read_only"] is True
    assert len(body["readiness_gates"]) == 4


def test_append_activity_and_overlay_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(tmp_path / "activity.jsonl"))
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "test-operator-token")
    headers = {"Authorization": "Bearer test-operator-token"}
    note = client.post("/api/roadmap/activity", headers=headers, json={
        "type": "note",
        "node": "tech-roadmap-system",
        "actor": "pytest",
        "text": "Validated the live roadmap API.",
        "details": {"artifact": "tests/test_smart_roadmap_api.py"},
    })
    assert note.status_code == 201, note.text
    assert note.json()["event"]["details"]["artifact"] == "tests/test_smart_roadmap_api.py"

    status = client.post("/api/roadmap/activity", headers=headers, json={
        "type": "node_status",
        "node": "tech-roadmap-system",
        "actor": "pytest",
        "text": "Roadmap UI implementation evidence is present.",
        "details": {"status": "in_progress", "scaffold_pct": 70, "exit_status": "in_progress"},
    })
    assert status.status_code == 201, status.text

    roadmap = client.get("/api/roadmap").json()
    node = next(n for n in roadmap["nodes"] if n["id"] == "tech-roadmap-system")
    assert node["effective_scaffold_pct"] == 70
    assert node["progress_source"] == "activity_overlay"
    assert node["activity_count"] == 2
    events = client.get("/api/roadmap/activity?node=tech-roadmap-system").json()["events"]
    assert len(events) == 2
    assert events[0]["ts"] >= events[1]["ts"]


def test_overlay_uses_full_activity_history(tmp_path, monkeypatch):
    path = tmp_path / "activity.jsonl"
    first = {
        "id": "first", "ts": "2026-01-01T00:00:00+00:00", "type": "node_status",
        "node": "tech-roadmap-system", "actor": "pytest", "text": "initial progress",
        "details": {"scaffold_pct": 66},
    }
    filler = {
        "id": "filler", "ts": "2026-01-01T00:00:01+00:00", "type": "note",
        "node": "", "actor": "pytest", "text": "unrelated note", "details": {},
    }
    lines = [json.dumps(first)] + [json.dumps({**filler, "id": f"filler-{i}"}) for i in range(5000)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(path))
    roadmap = client.get("/api/roadmap").json()
    node = next(n for n in roadmap["nodes"] if n["id"] == "tech-roadmap-system")
    assert node["effective_scaffold_pct"] == 66


def test_unicode_line_separators_survive_jsonl_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(tmp_path / "activity.jsonl"))
    note = client.post("/api/roadmap/activity", json={
        "type": "note",
        "node": "tech-roadmap-system",
        "actor": "pytest",
        "text": "first\u2028second\u2029third",
        "details": {"multiline": "alpha\u2028beta"},
    })
    assert note.status_code == 201, note.text
    events = client.get("/api/roadmap/activity?node=tech-roadmap-system").json()
    assert events["count"] == 1
    assert events["errors"] == []
    assert events["events"][0]["text"] == "first\u2028second\u2029third"


def test_activity_rejects_invalid_details_and_unknown_node(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(tmp_path / "activity.jsonl"))
    from app.services.roadmap import validate_details
    try:
        validate_details({"value": float("nan")})
        raise AssertionError("NaN details should be rejected")
    except ValueError as exc:
        assert "finite" in str(exc)
    unknown = client.post("/api/roadmap/activity", json={
        "type": "note",
        "node": "not-a-node",
        "actor": "pytest",
        "text": "bad node",
        "details": {},
    })
    assert unknown.status_code == 422
    assert not (tmp_path / "activity.jsonl").exists()


def test_progress_activity_requires_operator_token(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(tmp_path / "activity.jsonl"))
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)
    payload = {
        "type": "node_status",
        "node": "tech-roadmap-system",
        "actor": "pytest",
        "text": "unauthenticated progress claim",
        "details": {"scaffold_pct": 80},
    }
    unconfigured = client.post("/api/roadmap/activity", json=payload)
    assert unconfigured.status_code == 403

    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "test-operator-token")
    missing = client.post("/api/roadmap/activity", json=payload)
    wrong = client.post("/api/roadmap/activity", headers={"Authorization": "Bearer wrong"}, json=payload)
    assert missing.status_code == 401
    assert wrong.status_code == 401
    authed = client.post("/api/roadmap/activity", headers={"Authorization": "Bearer test-operator-token"}, json=payload)
    assert authed.status_code == 201
    unauthenticated_note = client.post("/api/roadmap/activity", json={
        "type": "note", "actor": "pytest", "text": "even notes require auth once configured", "details": {},
    })
    assert unauthenticated_note.status_code == 401


def test_auth_rate_limit_caps_all_token_checks(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(tmp_path / "activity.jsonl"))
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "test-operator-token")
    import app.services.roadmap as roadmap_service
    payload = {
        "type": "node_status",
        "node": "tech-roadmap-system",
        "actor": "pytest",
        "text": "rate limit cap check",
        "details": {"scaffold_pct": 80},
    }
    headers = {"Authorization": "Bearer test-operator-token"}
    with roadmap_service.RATE_LOCK:
        roadmap_service.REQUEST_TIMES.clear()
    valid_before_cap = client.post("/api/roadmap/activity", headers=headers, json=payload)
    assert valid_before_cap.status_code == 201
    with roadmap_service.RATE_LOCK:
        roadmap_service.REQUEST_TIMES.clear()
    for _ in range(30):
        response = client.post("/api/roadmap/activity", json=payload)
        assert response.status_code == 401
    throttled = client.post("/api/roadmap/activity", json=payload)
    assert throttled.status_code == 429
    valid_after_cap = client.post("/api/roadmap/activity", headers=headers, json=payload)
    assert valid_after_cap.status_code == 429
    with roadmap_service.RATE_LOCK:
        roadmap_service.REQUEST_TIMES.clear()


def test_operator_token_auth_handles_unicode_and_case(monkeypatch):
    from app.services.roadmap import valid_operator_token
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "töken-üñí")
    assert valid_operator_token("bearer töken-üñí") is True
    assert valid_operator_token("Bearer töken-üñí") is True
    assert valid_operator_token("BEARER töken-üñí") is True
    assert valid_operator_token("Bearer wrong") is False


def test_node_status_validation(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(tmp_path / "activity.jsonl"))
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "test-operator-token")
    bad = client.post("/api/roadmap/activity", headers={"Authorization": "Bearer test-operator-token"}, json={
        "type": "node_status",
        "node": "tech-roadmap-system",
        "actor": "pytest",
        "text": "invalid scaffold",
        "details": {"scaffold_pct": 101},
    })
    assert bad.status_code == 422


def test_sentinel_flags_malformed_activity(tmp_path, monkeypatch):
    path = tmp_path / "activity.jsonl"
    path.write_text("not-json\n", encoding="utf-8")
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(path))
    body = client.get("/api/roadmap/sentinel").json()
    assert body["counts"]["critical"] >= 1
    assert any(f["code"] == "activity_store" for f in body["findings"])


def test_invalid_yaml_returns_sentinel_diagnostic(tmp_path, monkeypatch):
    invalid = tmp_path / "invalid-roadmap.yaml"
    invalid.write_text("nodes: [unclosed\n", encoding="utf-8")
    import app.services.roadmap as roadmap_service
    monkeypatch.setattr(roadmap_service, "ROADMAP_PATH", invalid)
    response = client.get("/api/roadmap/sentinel")
    assert response.status_code == 200
    body = response.json()
    assert body["counts"]["critical"] >= 1
    assert any(f["code"] == "canonical_schema" and "invalid YAML" in f["message"] for f in body["findings"])


def test_empty_write_override_uses_demo_default(monkeypatch):
    from app.services.roadmap import write_enabled
    monkeypatch.setenv("ROADMAP_ACTIVITY_WRITE", "")
    monkeypatch.delenv("ROADMAP_DATABASE_URL", raising=False)
    assert write_enabled("demo") is True
    assert write_enabled("live") is False


def test_roadmap_activity_sqlite_database_roundtrip(tmp_path, monkeypatch):
    db_path = tmp_path / "activity.db"
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(tmp_path / "activity.jsonl"))
    monkeypatch.setenv("ROADMAP_DATABASE_URL", "sqlite:///" + str(db_path))
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "test-operator-token")
    headers = {"Authorization": "Bearer test-operator-token"}
    response = client.post("/api/roadmap/activity", headers=headers, json={
        "type": "note",
        "node": "tech-roadmap-system",
        "actor": "pytest",
        "text": "sqlite roadmap activity roundtrip",
        "details": {"artifact": "tests/test_smart_roadmap_api.py"},
    })
    assert response.status_code == 201, response.text
    assert response.json()["persistence"]["mode"] == "sql_operational_store"
    assert response.json()["persistence"]["path"] is None
    assert not (tmp_path / "activity.jsonl").exists()

    import sqlite3
    rows = sqlite3.connect(db_path).execute(
        "SELECT record_type, geography_id, payload FROM nourishos_roadmap_activity"
    ).fetchall()
    assert len(rows) == 1
    assert rows[0][0] == "note"
    assert rows[0][1] == ""
    assert "sqlite roadmap activity roundtrip" in rows[0][2]

    events = client.get("/api/roadmap/activity?node=tech-roadmap-system").json()
    assert events["count"] == 1
    assert events["errors"] == []
    assert events["events"][0]["text"] == "sqlite roadmap activity roundtrip"


def test_roadmap_activity_database_failure_fails_closed_without_jsonl(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_ACTIVITY_PATH", str(tmp_path / "activity.jsonl"))
    monkeypatch.setenv("ROADMAP_DATABASE_URL", "oracle://example.invalid/db")
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "test-operator-token")
    response = client.post("/api/roadmap/activity", headers={"Authorization": "Bearer test-operator-token"}, json={
        "type": "note",
        "actor": "pytest",
        "text": "must fail closed when the configured database is unsupported",
        "details": {},
    })
    assert response.status_code == 503
    assert "Activity store unavailable" in response.json()["detail"]
    assert not (tmp_path / "activity.jsonl").exists()

def test_database_backed_notes_require_operator_token(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_DATABASE_URL", "sqlite:///" + str(tmp_path / "activity.db"))
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)
    payload = {"type": "note", "actor": "pytest", "text": "unauthenticated durable note", "details": {}}

    unconfigured = client.post("/api/roadmap/activity", json=payload)
    assert unconfigured.status_code == 403

    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "test-operator-token")
    missing = client.post("/api/roadmap/activity", json=payload)
    assert missing.status_code == 401
    authed = client.post(
        "/api/roadmap/activity",
        headers={"Authorization": "Bearer test-operator-token"},
        json=payload,
    )
    assert authed.status_code == 201


def test_sql_backend_remains_visible_when_writes_are_explicitly_disabled(tmp_path, monkeypatch):
    monkeypatch.setenv("ROADMAP_DATABASE_URL", "sqlite:///" + str(tmp_path / "activity.db"))
    monkeypatch.setenv("ROADMAP_ACTIVITY_WRITE", "false")
    from app.services.roadmap import persistence_info

    info = persistence_info("demo")

    assert info["mode"] == "sql_operational_store"
    assert info["write_enabled"] is False
    assert info["path"] is None
