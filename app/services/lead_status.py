"""Append-only lead qualification workflow state.

Lead status events turn the ranked screening list into an operator pipeline.
They are workflow records only: contacting a lead, engaging a partner or
rejecting an opportunity never happens automatically from a status change.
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
DEFAULT_STATUS_PATH = ROOT / "data" / "runtime" / "lead-status-events.jsonl"
STATUS_TABLE = "nourishos_lead_status_events"
WRITE_LOCK = Lock()

LEAD_STATUSES = {"new", "researching", "qualified", "contacted", "partner_engaged", "rejected"}
DISALLOWED_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def status_path():
    return Path(os.getenv("LEAD_STATUS_PATH", str(DEFAULT_STATUS_PATH)))


def database_configured():
    return bool((os.getenv("LEAD_STATUS_DATABASE_URL") or "").strip())


def write_enabled(data_mode="demo"):
    override = (os.getenv("LEAD_STATUS_WRITE") or "").strip().lower()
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
        "path": str(status_path()) if backend == "jsonl_development_fallback" else None,
        "boundary": "Append-only lead workflow state; not CRM synchronization, outreach delivery or partner commitment evidence.",
    }


def validate_status_event(payload):
    status = str(payload.get("status") or "").strip().lower()
    actor = str(payload.get("actor") or "").strip()
    notes = str(payload.get("notes") or "").strip()
    geography_id = str(payload.get("geography_id") or "").strip()
    if status not in LEAD_STATUSES:
        raise ValueError("status must be one of: contacted, new, partner_engaged, qualified, rejected, researching")
    if not actor or len(actor) > 120 or DISALLOWED_CONTROL_RE.search(actor):
        raise ValueError("actor is required, printable and at most 120 characters")
    if len(notes) > 1000 or "\x00" in notes or DISALLOWED_CONTROL_RE.search(notes):
        raise ValueError("notes must be printable and at most 1000 characters")
    return {
        "schema_version": "nourishos.lead_status_event.v1",
        "id": str(uuid.uuid4()),
        "received_at": utc_now(),
        "type": "lead_status",
        "geography_id": geography_id,
        "status": status,
        "actor": actor,
        "notes": notes,
    }


def append_status_event(payload):
    record = validate_status_event(payload)
    if database_configured():
        append_record(os.environ["LEAD_STATUS_DATABASE_URL"], STATUS_TABLE, record)
        return record
    path = status_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with WRITE_LOCK:
        if path.exists():
            os.chmod(path, 0o600)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    return record


def read_status_events():
    if database_configured():
        return read_records(os.environ["LEAD_STATUS_DATABASE_URL"], STATUS_TABLE, label="lead status")
    path = status_path()
    records, errors = [], []
    if not path.exists():
        return records, errors
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except OSError as exc:
        return [], [f"lead status store unreadable: {exc.__class__.__name__}"]
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            if not isinstance(record, dict) or not record.get("id") or not record.get("received_at"):
                raise ValueError("missing lead status identity")
            records.append(record)
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"lead status line {line_no}: {exc}")
    return records, errors


def lead_status_snapshot(data_mode="demo", history_limit=50):
    records, errors = read_status_events()
    records = [r for r in records if r.get("type") == "lead_status"]
    current = {}
    counts = {status: 0 for status in sorted(LEAD_STATUSES)}
    for record in records:
        current[record.get("geography_id")] = record
    for record in current.values():
        counts[record.get("status", "new")] = counts.get(record.get("status", "new"), 0) + 1
    return {
        "schema_version": "nourishos.lead_status.v1",
        "generated_at": utc_now(),
        "statuses": current,
        "counts": counts,
        "history": list(reversed(records))[:history_limit],
        "persistence": persistence_info(data_mode),
        "boundary": "Lead status is operator workflow state only. It never sends outreach, proves partner engagement or records a funding commitment automatically.",
        "errors": errors,
    }
