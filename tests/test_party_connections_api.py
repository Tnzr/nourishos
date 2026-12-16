import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from backend.main import app  # noqa: E402

client = TestClient(app)
GEOID = "12086011408"
PARTY = "feeding_south_florida"


def _payload(**overrides):
    payload = {
        "action": "update_rationale",
        "actor": "pytest operator",
        "operator_rationale": "Nutrition-health burden and access need make distribution infrastructure relevant.",
    }
    payload.update(overrides)
    return payload


def test_party_connection_jsonl_roundtrip_and_latest_state(monkeypatch, tmp_path):
    path = tmp_path / "party-connections.jsonl"
    monkeypatch.setenv("PARTY_CONNECTION_PATH", str(path))
    monkeypatch.delenv("PARTY_CONNECTION_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    initial = client.get(f"/api/leads/{GEOID}/party-connections")
    assert initial.status_code == 200
    assert initial.json()["connections"] == {}

    first = client.post(f"/api/leads/{GEOID}/party-connections/{PARTY}", json=_payload())
    assert first.status_code == 201, first.text
    second = client.post(
        f"/api/leads/{GEOID}/party-connections/{PARTY}",
        json=_payload(action="approve_for_contact", notes="verify current food bank network contact before outreach"),
    )
    assert second.status_code == 201, second.text

    snapshot = client.get(f"/api/leads/{GEOID}/party-connections")
    assert snapshot.status_code == 200
    body = snapshot.json()
    assert body["connections"][PARTY]["status"] == "approved_for_contact"
    assert body["counts"]["approved_for_contact"] == 1
    assert body["history"][0]["action"] == "approve_for_contact"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_rationale_update_does_not_revert_contact_approval(monkeypatch, tmp_path):
    monkeypatch.setenv("PARTY_CONNECTION_PATH", str(tmp_path / "party-connections.jsonl"))
    monkeypatch.delenv("PARTY_CONNECTION_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    approved = client.post(
        f"/api/leads/{GEOID}/party-connections/{PARTY}",
        json=_payload(action="approve_for_contact", notes="approved after verification", operator_rationale="initial fit"),
    )
    assert approved.status_code == 201, approved.text
    edited = client.post(
        f"/api/leads/{GEOID}/party-connections/{PARTY}",
        json=_payload(operator_rationale="updated fit after community feedback"),
    )
    assert edited.status_code == 201, edited.text

    snapshot = client.get(f"/api/leads/{GEOID}/party-connections")
    body = snapshot.json()
    assert body["connections"][PARTY]["status"] == "approved_for_contact"
    assert body["connections"][PARTY]["action"] == "approve_for_contact"
    assert body["connections"][PARTY]["operator_rationale"] == "updated fit after community feedback"
    assert body["connections"][PARTY]["operator_rationale_updated_at"]
    assert body["connections"][PARTY]["rationale_event_id"] != body["connections"][PARTY]["id"]
    assert body["counts"]["approved_for_contact"] == 1


def test_party_connection_requires_rationale_and_outcome_notes(monkeypatch, tmp_path):
    monkeypatch.setenv("PARTY_CONNECTION_PATH", str(tmp_path / "party-connections.jsonl"))
    monkeypatch.delenv("PARTY_CONNECTION_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    missing_rationale = client.post(
        f"/api/leads/{GEOID}/party-connections/{PARTY}",
        json=_payload(operator_rationale=""),
    )
    assert missing_rationale.status_code == 400
    assert "operator_rationale is required" in missing_rationale.json()["detail"]

    missing_notes = client.post(
        f"/api/leads/{GEOID}/party-connections/{PARTY}",
        json=_payload(action="record_introduction", notes=""),
    )
    assert missing_notes.status_code == 400
    assert "notes are required" in missing_notes.json()["detail"]


def test_party_connection_sqlite_roundtrip_requires_operator_token(monkeypatch, tmp_path):
    monkeypatch.setenv("PARTY_CONNECTION_DATABASE_URL", "sqlite:///" + str(tmp_path / "party-connections.db"))
    monkeypatch.setenv("PARTY_CONNECTION_PATH", str(tmp_path / "fallback.jsonl"))
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    unconfigured = client.post(f"/api/leads/{GEOID}/party-connections/{PARTY}", json=_payload())
    assert unconfigured.status_code == 403

    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "party-test-token")
    missing = client.post(f"/api/leads/{GEOID}/party-connections/{PARTY}", json=_payload())
    assert missing.status_code == 401

    created = client.post(
        f"/api/leads/{GEOID}/party-connections/{PARTY}",
        headers={"Authorization": "Bearer party-test-token"},
        json=_payload(action="defer", notes="wait for community listening session"),
    )
    assert created.status_code == 201, created.text
    assert created.json()["party_connections"]["persistence"]["backend"] == "sql_operational_store"

    snapshot = client.get(f"/api/leads/{GEOID}/party-connections", headers={"Authorization": "Bearer party-test-token"})
    assert snapshot.status_code == 200
    assert snapshot.json()["connections"][PARTY]["status"] == "deferred"
    assert not (tmp_path / "fallback.jsonl").exists()


def test_party_connection_unsupported_scheme_fails_closed(monkeypatch, tmp_path):
    fallback = tmp_path / "fallback.jsonl"
    monkeypatch.setenv("PARTY_CONNECTION_DATABASE_URL", "mysql://example.invalid/db")
    monkeypatch.setenv("PARTY_CONNECTION_PATH", str(fallback))
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "party-test-token")

    response = client.post(
        f"/api/leads/{GEOID}/party-connections/{PARTY}",
        headers={"Authorization": "Bearer party-test-token"},
        json=_payload(),
    )
    assert response.status_code == 503
    assert not fallback.exists()


def test_outreach_targets_explain_match_rationale():
    response = client.get(f"/api/outreach/{GEOID}")
    assert response.status_code == 200
    targets = response.json()["targets"]
    assert targets
    for target in targets:
        assert len(target["match_reasons"]) == 2
        assert target["verification_required"] is True
        assert target["seeded_demo_record"] is True
