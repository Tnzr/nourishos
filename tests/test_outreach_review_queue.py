import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from backend.main import app  # noqa: E402

client = TestClient(app)
ARTIFACTS = ["email", "flyer", "packet", "petition"]


def _lead_ids(count=3):
    rows = client.get(f"/api/leads?limit={count}").json()["leads"]
    return [row["geography_id"] for row in rows]


def test_review_queue_aggregates_cross_geography_states(monkeypatch, tmp_path):
    path = tmp_path / "reviews.jsonl"
    monkeypatch.setenv("OUTREACH_REVIEW_PATH", str(path))
    monkeypatch.delenv("OUTREACH_REVIEW_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)
    geo1, geo2, geo3 = _lead_ids(3)

    initial = client.get("/api/review-queue?limit=3")
    assert initial.status_code == 200
    assert initial.json()["counts"]["unreviewed"] == 3
    assert all(item["queue_status"] == "unreviewed" for item in initial.json()["items"])

    for artifact in ARTIFACTS:
        response = client.post(
            f"/api/outreach/{geo1}/review",
            json={"artifact_type": artifact, "action": "approved", "actor": "pytest operator"},
        )
        assert response.status_code == 201, response.text
    changes = client.post(
        f"/api/outreach/{geo2}/review",
        json={"artifact_type": "email", "action": "needs_changes", "actor": "pytest operator", "notes": "verify the contact owner"},
    )
    assert changes.status_code == 201, changes.text
    rejected = client.post(
        f"/api/outreach/{geo3}/review",
        json={"artifact_type": "flyer", "action": "rejected", "actor": "pytest operator", "notes": "translation not yet community reviewed"},
    )
    assert rejected.status_code == 201, rejected.text

    queue = client.get("/api/review-queue?limit=3")
    assert queue.status_code == 200
    body = queue.json()
    by_geo = {item["geography_id"]: item for item in body["items"]}
    assert by_geo[geo1]["queue_status"] == "ready_for_manual_handoff"
    assert by_geo[geo1]["approved_count"] == 4
    assert by_geo[geo2]["queue_status"] == "needs_changes"
    assert by_geo[geo2]["latest_decision"]["notes"] == "verify the contact owner"
    assert by_geo[geo3]["queue_status"] == "blocked_by_rejection"
    assert body["counts"]["ready_for_manual_handoff"] == 1
    assert body["counts"]["needs_changes"] == 1
    assert body["counts"]["blocked_by_rejection"] == 1
    assert body["items"][0]["queue_status"] == "needs_changes"
    assert body["artifact_counts"]["email"]["needs_changes"] == 1


def test_review_queue_reports_malformed_jsonl_errors(monkeypatch, tmp_path):
    path = tmp_path / "reviews.jsonl"
    path.write_text('{"broken"\n', encoding="utf-8")
    monkeypatch.setenv("OUTREACH_REVIEW_PATH", str(path))
    monkeypatch.delenv("OUTREACH_REVIEW_DATABASE_URL", raising=False)
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)

    response = client.get("/api/review-queue?limit=2")
    assert response.status_code == 200
    assert response.json()["errors"]
    assert all(item["queue_status"] == "unreviewed" for item in response.json()["items"])


def test_review_queue_uses_operator_auth_when_sql_configured(monkeypatch, tmp_path):
    monkeypatch.setenv("OUTREACH_REVIEW_DATABASE_URL", "sqlite:///" + str(tmp_path / "reviews.db"))
    monkeypatch.delenv("ROADMAP_OPERATOR_TOKEN", raising=False)
    assert client.get("/api/review-queue?limit=2").status_code == 403

    monkeypatch.setenv("ROADMAP_OPERATOR_TOKEN", "queue-test-token")
    assert client.get("/api/review-queue?limit=2").status_code == 401
    authorized = client.get("/api/review-queue?limit=2", headers={"Authorization": "Bearer queue-test-token"})
    assert authorized.status_code == 200
    assert authorized.json()["persistence"]["backend"] == "sql_operational_store"
