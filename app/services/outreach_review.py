"""Human approval state for outreach artifacts.

Review decisions are append-only operational events. SQL is the preferred store;
JSONL is a clearly labeled owner-only development fallback. Decisions never send
outreach, submit petitions or publish artifacts by themselves.
"""
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from app.services.operational_store import append_record, read_records
from app.services.roadmap import operator_token_configured

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REVIEW_PATH = ROOT / "data" / "runtime" / "outreach-reviews.jsonl"
REVIEW_TABLE = "nourishos_outreach_reviews"
WRITE_LOCK = Lock()

ARTIFACT_TYPES = {"packet", "email", "petition", "flyer"}
REVIEW_ACTIONS = {"approved", "needs_changes", "rejected"}
DISALLOWED_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def review_path():
    return Path(os.getenv("OUTREACH_REVIEW_PATH", str(DEFAULT_REVIEW_PATH)))


def database_configured():
    return bool((os.getenv("OUTREACH_REVIEW_DATABASE_URL") or "").strip())


def write_enabled(data_mode="demo"):
    override = (os.getenv("OUTREACH_REVIEW_WRITE") or "").strip().lower()
    if override:
        return override in {"1", "true", "yes", "on"}
    if database_configured():
        return True
    return data_mode == "demo"


def auth_required():
    return database_configured() or operator_token_configured()


def persistence_info(data_mode="demo"):
    configured = database_configured()
    enabled = write_enabled(data_mode)
    if configured:
        backend = "sql_operational_store"
    elif enabled:
        backend = "jsonl_development_fallback"
    else:
        backend = "disabled"
    return {
        "backend": backend,
        "write_enabled": enabled,
        "database_configured": configured,
        "auth_required": auth_required(),
        "path": str(review_path()) if backend == "jsonl_development_fallback" else None,
        "boundary": "Append-only operator review decisions; not outreach delivery, publication consent or a security audit log.",
    }


def validate_review(payload):
    artifact_type = str(payload.get("artifact_type") or "").strip().lower()
    action = str(payload.get("action") or "").strip().lower()
    actor = str(payload.get("actor") or "").strip()
    notes = str(payload.get("notes") or "").strip()
    geography_id = str(payload.get("geography_id") or "").strip()
    if artifact_type not in ARTIFACT_TYPES:
        raise ValueError("artifact_type must be one of: email, flyer, packet, petition")
    if action not in REVIEW_ACTIONS:
        raise ValueError("action must be one of: approved, needs_changes, rejected")
    if not actor or len(actor) > 120 or DISALLOWED_CONTROL_RE.search(actor):
        raise ValueError("actor is required, printable and at most 120 characters")
    if len(notes) > 1000 or "\x00" in notes or DISALLOWED_CONTROL_RE.search(notes):
        raise ValueError("notes must be printable and at most 1000 characters")
    if action in {"needs_changes", "rejected"} and not notes:
        raise ValueError("notes are required when requesting changes or rejecting an artifact")
    return {
        "schema_version": "nourishos.outreach_review_event.v1",
        "id": str(uuid.uuid4()),
        "received_at": utc_now(),
        "type": "review_decision",
        "geography_id": geography_id,
        "artifact_type": artifact_type,
        "action": action,
        "actor": actor,
        "notes": notes,
    }


def append_review(payload):
    record = validate_review(payload)
    if database_configured():
        append_record(os.environ["OUTREACH_REVIEW_DATABASE_URL"], REVIEW_TABLE, record)
        return record
    path = review_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with WRITE_LOCK:
        if path.exists():
            os.chmod(path, 0o600)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    return record


def read_reviews():
    if database_configured():
        return read_records(os.environ["OUTREACH_REVIEW_DATABASE_URL"], REVIEW_TABLE, label="outreach review")
    path = review_path()
    records, errors = [], []
    if not path.exists():
        return records, errors
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except OSError as exc:
        return [], [f"outreach review store unreadable: {exc.__class__.__name__}"]
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            if not isinstance(record, dict) or not record.get("id") or not record.get("received_at"):
                raise ValueError("missing review identity")
            records.append(record)
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"outreach review line {line_no}: {exc}")
    return records, errors


def review_state(geoid, data_mode="demo", history_limit=20):
    geoid = str(geoid)
    records, errors = read_reviews()
    records = [r for r in records if r.get("geography_id") == geoid and r.get("type") == "review_decision"]
    states = []
    for artifact_type in sorted(ARTIFACT_TYPES):
        artifact_records = [r for r in records if r.get("artifact_type") == artifact_type]
        latest = artifact_records[-1] if artifact_records else None
        states.append({
            "artifact_type": artifact_type,
            "status": latest.get("action") if latest else "unreviewed",
            "decision_count": len(artifact_records),
            "last_decision": latest,
        })
    return {
        "schema_version": "nourishos.outreach_review.v1",
        "generated_at": utc_now(),
        "geography_id": geoid,
        "artifact_states": states,
        "approved_artifact_types": sorted(item["artifact_type"] for item in states if item["status"] == "approved"),
        "all_artifacts_approved": bool(states) and all(item["status"] == "approved" for item in states),
        "history": list(reversed(records))[:history_limit],
        "persistence": persistence_info(data_mode),
        "boundary": "Review decisions are operator workflow state only. They never send outreach, publish artifacts or submit petitions automatically.",
        "errors": errors,
    }

def _compact_decision(record):
    if not record:
        return None
    return {
        "id": record.get("id"),
        "received_at": record.get("received_at"),
        "action": record.get("action"),
        "actor": record.get("actor"),
        "notes": record.get("notes", ""),
    }


def review_queue(leads, data_mode="demo", history_limit=100):
    """Aggregate artifact review state across a ranked lead list.

    Queue status is operator workflow state only; `ready_for_manual_handoff`
    means all four artifact types have approvals, not that anything may be sent
    automatically.
    """
    records, errors = read_reviews()
    records = [r for r in records if r.get("type") == "review_decision"]
    queue_priority = {
        "needs_changes": 0,
        "blocked_by_rejection": 1,
        "partially_reviewed": 2,
        "unreviewed": 3,
        "ready_for_manual_handoff": 4,
    }
    items = []
    counts = {status: 0 for status in queue_priority}
    artifact_counts = {
        artifact: {"approved": 0, "needs_changes": 0, "rejected": 0, "unreviewed": 0}
        for artifact in sorted(ARTIFACT_TYPES)
    }
    for lead in leads:
        geoid = str(lead.get("geography_id"))
        geo_records = [r for r in records if r.get("geography_id") == geoid]
        states = []
        for artifact_type in sorted(ARTIFACT_TYPES):
            artifact_records = [r for r in geo_records if r.get("artifact_type") == artifact_type]
            latest = artifact_records[-1] if artifact_records else None
            status = latest.get("action") if latest else "unreviewed"
            artifact_counts[artifact_type][status] = artifact_counts[artifact_type].get(status, 0) + 1
            states.append({
                "artifact_type": artifact_type,
                "status": status,
                "decision_count": len(artifact_records),
                "last_decision": _compact_decision(latest),
            })
        if any(item["status"] == "needs_changes" for item in states):
            queue_status = "needs_changes"
        elif any(item["status"] == "rejected" for item in states):
            queue_status = "blocked_by_rejection"
        elif all(item["status"] == "approved" for item in states):
            queue_status = "ready_for_manual_handoff"
        elif any(item["status"] == "approved" for item in states):
            queue_status = "partially_reviewed"
        else:
            queue_status = "unreviewed"
        counts[queue_status] += 1
        items.append({
            "geography_id": geoid,
            "lead_score": lead.get("lead_score"),
            "need_index": lead.get("need_index"),
            "opportunity_index": lead.get("opportunity_index"),
            "queue_status": queue_status,
            "artifact_states": states,
            "approved_count": sum(1 for item in states if item["status"] == "approved"),
            "open_count": sum(1 for item in states if item["status"] in {"unreviewed", "needs_changes"}),
            "latest_decision": _compact_decision(geo_records[-1] if geo_records else None),
        })
    items.sort(key=lambda item: (queue_priority[item["queue_status"]], -(item.get("lead_score") or 0)))
    return {
        "schema_version": "nourishos.outreach_review_queue.v1",
        "generated_at": utc_now(),
        "items": items,
        "counts": counts,
        "artifact_counts": artifact_counts,
        "history": list(reversed(records))[:history_limit],
        "persistence": persistence_info(data_mode),
        "boundary": "Cross-geography review state is operator workflow state only. Approval never sends outreach, publishes artifacts, submits petitions or authorizes autonomous contact.",
        "errors": errors,
    }
