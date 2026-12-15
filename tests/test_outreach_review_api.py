import os
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)
GEOID = "12086011408"


def _payload(**overrides):
    payload = {
        "artifact_type": "email",
        "action": "approved",
        "actor": "pytest reviewer",
        "notes": "evidence and recipient verification complete",
    }
    payload.update(overrides)
    return payload


def test_outreach_review_jsonl_roundtrip_and_latest_state(monkeypatch, tmp_path):
    path = tmp_path / "reviews.jsonl"
    monkeypatch.setenv("OUTREACH_REVIEW_PATH", str(path))
    monkeypatch.delenv("OUTREACH_REVIEW_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    initial = client.get(f"/api/outreach/{GEOID}/review")
    assert initial.status_code == 200
    assert initial.json()["artifact_states"][0]["status"] == "unreviewed"

    approved = client.post(f"/api/outreach/{GEOID}/review", json=_payload())
    assert approved.status_code == 201, approved.text
    changes = client.post(
        f"/api/outreach/{GEOID}/review",
        json=_payload(action="needs_changes", notes="verify the current office before sending"),
    )
    assert changes.status_code == 201, changes.text

    state = client.get(f"/api/outreach/{GEOID}/review")
    assert state.status_code == 200
    body = state.json()
    email_state = next(item for item in body["artifact_states"] if item["artifact_type"] == "email")
    assert email_state["status"] == "needs_changes"
    assert email_state["decision_count"] == 2
    assert body["all_artifacts_approved"] is False
    assert body["history"][0]["notes"] == "verify the current office before sending"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_outreach_review_requires_notes_for_negative_decisions(monkeypatch, tmp_path):
    monkeypatch.setenv("OUTREACH_REVIEW_PATH", str(tmp_path / "reviews.jsonl"))
    monkeypatch.delenv("OUTREACH_REVIEW_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    response = client.post(f"/api/outreach/{GEOID}/review", json=_payload(action="rejected", notes=""))
    assert response.status_code == 400
    assert "notes are required" in response.json()["detail"]


def test_outreach_review_sqlite_roundtrip_requires_operator_token(monkeypatch, tmp_path):
    monkeypatch.setenv("OUTREACH_REVIEW_DATABASE_URL", "sqlite:///" + str(tmp_path / "reviews.db"))
    monkeypatch.setenv("OUTREACH_REVIEW_PATH", str(tmp_path / "fallback.jsonl"))
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    unconfigured = client.post(f"/api/outreach/{GEOID}/review", json=_payload())
    assert unconfigured.status_code == 403

    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "review-test-token")
    missing = client.post(f"/api/outreach/{GEOID}/review", json=_payload())
    assert missing.status_code == 401

    created = client.post(
        f"/api/outreach/{GEOID}/review",
        headers={"Authorization": "Bearer review-test-token"},
        json=_payload(artifact_type="packet"),
    )
    assert created.status_code == 201, created.text
    assert created.json()["review"]["persistence"]["backend"] == "sql_operational_store"

    unauthenticated_read = client.get(f"/api/outreach/{GEOID}/review")
    assert unauthenticated_read.status_code == 401
    state = client.get(
        f"/api/outreach/{GEOID}/review",
        headers={"Authorization": "Bearer review-test-token"},
    )
    assert state.status_code == 200
    packet_state = next(item for item in state.json()["artifact_states"] if item["artifact_type"] == "packet")
    assert packet_state["status"] == "approved"
    assert not (tmp_path / "fallback.jsonl").exists()


def test_outreach_review_unsupported_scheme_fails_closed(monkeypatch, tmp_path):
    fallback = tmp_path / "fallback.jsonl"
    monkeypatch.setenv("OUTREACH_REVIEW_DATABASE_URL", "mysql://example.invalid/db")
    monkeypatch.setenv("OUTREACH_REVIEW_PATH", str(fallback))
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "review-test-token")

    response = client.post(
        f"/api/outreach/{GEOID}/review",
        headers={"Authorization": "Bearer review-test-token"},
        json=_payload(),
    )
    assert response.status_code == 503
    assert not fallback.exists()

def test_valid_review_tokens_do_not_consume_failed_auth_quota(monkeypatch, tmp_path):
    monkeypatch.setenv("OUTREACH_REVIEW_PATH", str(tmp_path / "reviews.jsonl"))
    monkeypatch.delenv("OUTREACH_REVIEW_DATABASE_URL", raising=False)
    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "review-test-token")

    from app.services.roadmap import REQUEST_TIMES
    REQUEST_TIMES.clear()
    headers = {"Authorization": "Bearer review-test-token"}
    for _ in range(11):
        response = client.get(f"/api/outreach/{GEOID}/review", headers=headers)
        assert response.status_code == 200, response.text

