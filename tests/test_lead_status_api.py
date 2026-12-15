import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from backend.main import app  # noqa: E402

client = TestClient(app)
GEOID = "12086011408"


def _payload(**overrides):
    payload = {"status": "researching", "actor": "pytest operator", "notes": "verifying partners and site constraints"}
    payload.update(overrides)
    return payload


def test_lead_status_jsonl_roundtrip_and_latest_state(monkeypatch, tmp_path):
    path = tmp_path / "lead-status.jsonl"
    monkeypatch.setenv("LEAD_STATUS_PATH", str(path))
    monkeypatch.delenv("LEAD_STATUS_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    initial = client.get("/api/leads/status")
    assert initial.status_code == 200
    assert initial.json()["statuses"] == {}

    first = client.post(f"/api/leads/{GEOID}/status", json=_payload())
    assert first.status_code == 201, first.text
    second = client.post(f"/api/leads/{GEOID}/status", json=_payload(status="qualified", notes="partner roles and evidence verified"))
    assert second.status_code == 201, second.text

    snapshot = client.get("/api/leads/status")
    assert snapshot.status_code == 200
    body = snapshot.json()
    assert body["statuses"][GEOID]["status"] == "qualified"
    assert body["counts"]["qualified"] == 1
    assert body["history"][0]["notes"] == "partner roles and evidence verified"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_lead_status_rejects_invalid_status(monkeypatch, tmp_path):
    monkeypatch.setenv("LEAD_STATUS_PATH", str(tmp_path / "lead-status.jsonl"))
    monkeypatch.delenv("LEAD_STATUS_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    response = client.post(f"/api/leads/{GEOID}/status", json=_payload(status="committed"))
    assert response.status_code == 400
    assert "status must be one of" in response.json()["detail"]


def test_lead_status_sqlite_roundtrip_requires_operator_token(monkeypatch, tmp_path):
    monkeypatch.setenv("LEAD_STATUS_DATABASE_URL", "sqlite:///" + str(tmp_path / "lead-status.db"))
    monkeypatch.setenv("LEAD_STATUS_PATH", str(tmp_path / "fallback.jsonl"))
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    unconfigured = client.post(f"/api/leads/{GEOID}/status", json=_payload())
    assert unconfigured.status_code == 403

    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "lead-test-token")
    missing = client.post(f"/api/leads/{GEOID}/status", json=_payload())
    assert missing.status_code == 401

    created = client.post(
        f"/api/leads/{GEOID}/status",
        headers={"Authorization": "Bearer lead-test-token"},
        json=_payload(status="contacted"),
    )
    assert created.status_code == 201, created.text
    assert created.json()["lead_statuses"]["persistence"]["backend"] == "sql_operational_store"

    snapshot = client.get("/api/leads/status", headers={"Authorization": "Bearer lead-test-token"})
    assert snapshot.status_code == 200
    assert snapshot.json()["statuses"][GEOID]["status"] == "contacted"
    assert not (tmp_path / "fallback.jsonl").exists()


def test_lead_status_unsupported_scheme_fails_closed(monkeypatch, tmp_path):
    fallback = tmp_path / "fallback.jsonl"
    monkeypatch.setenv("LEAD_STATUS_DATABASE_URL", "mysql://example.invalid/db")
    monkeypatch.setenv("LEAD_STATUS_PATH", str(fallback))
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "lead-test-token")

    response = client.post(
        f"/api/leads/{GEOID}/status",
        headers={"Authorization": "Bearer lead-test-token"},
        json=_payload(),
    )
    assert response.status_code == 503
    assert not fallback.exists()
