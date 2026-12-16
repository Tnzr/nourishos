"""Append-only party connection workflow state.

Connection events coordinate human review of seeded party matches. They never
send introductions, synchronize a CRM, prove partner engagement or record a
funding commitment automatically.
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
DEFAULT_CONNECTION_PATH = ROOT / "data" / "runtime" / "party-connection-events.jsonl"
CONNECTION_TABLE = "nourishos_party_connection_events"
WRITE_LOCK = Lock()

CONNECTION_ACTIONS = {"update_rationale", "approve_for_contact", "defer", "reject", "record_introduction"}
ACTION_STATUSES = {
    "update_rationale": "suggested",
    "approve_for_contact": "approved_for_contact",
    "defer": "deferred",
    "reject": "rejected",
    "record_introduction": "introduction_recorded",
}
CONNECTION_STATUSES = set(ACTION_STATUSES.values())
DISALLOWED_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def connection_path():
    return Path(os.getenv("PARTY_CONNECTION_PATH", str(DEFAULT_CONNECTION_PATH)))


def database_configured():
    return bool((os.getenv("PARTY_CONNECTION_DATABASE_URL") or "").strip())


def write_enabled(data_mode="demo"):
    override = (os.getenv("PARTY_CONNECTION_WRITE") or "").strip().lower()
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
        "path": str(connection_path()) if backend == "jsonl_development_fallback" else None,
        "boundary": "Append-only party connection workflow state; not outreach delivery, CRM synchronization or partner commitment evidence.",
    }


def _printable(value, field, max_length):
    if len(value) > max_length or DISALLOWED_CONTROL_RE.search(value):
        raise ValueError(f"{field} must be printable and at most {max_length} characters")


def validate_connection_event(payload):
    action = str(payload.get("action") or "").strip().lower()
    actor = str(payload.get("actor") or "").strip()
    notes = str(payload.get("notes") or "").strip()
    operator_rationale = str(payload.get("operator_rationale") or "").strip()
    geography_id = str(payload.get("geography_id") or "").strip()
    party_id = str(payload.get("party_id") or "").strip()
    if action not in CONNECTION_ACTIONS:
        raise ValueError("action must be one of: approve_for_contact, defer, record_introduction, reject, update_rationale")
    if not party_id or len(party_id) > 120 or DISALLOWED_CONTROL_RE.search(party_id):
        raise ValueError("party_id is required, printable and at most 120 characters")
    if not actor or len(actor) > 120 or DISALLOWED_CONTROL_RE.search(actor):
        raise ValueError("actor is required, printable and at most 120 characters")
    _printable(notes, "notes", 1000)
    _printable(operator_rationale, "operator_rationale", 1000)
    if action == "update_rationale" and not operator_rationale:
        raise ValueError("operator_rationale is required when updating match rationale")
    if action in {"reject", "record_introduction"} and not notes:
        raise ValueError(f"notes are required when action is {action}")
    return {
        "schema_version": "nourishos.party_connection_event.v1",
        "id": str(uuid.uuid4()),
        "received_at": utc_now(),
        "type": "party_connection",
        "geography_id": geography_id,
        "party_id": party_id,
        "action": action,
        "status": ACTION_STATUSES[action],
        "actor": actor,
        "notes": notes,
        "operator_rationale": operator_rationale,
    }


def append_connection_event(payload):
    record = validate_connection_event(payload)
    if database_configured():
        append_record(os.environ["PARTY_CONNECTION_DATABASE_URL"], CONNECTION_TABLE, record)
        return record
    path = connection_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with WRITE_LOCK:
        if path.exists():
            os.chmod(path, 0o600)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    return record


def read_connection_events():
    if database_configured():
        return read_records(os.environ["PARTY_CONNECTION_DATABASE_URL"], CONNECTION_TABLE, label="party connection")
    path = connection_path()
    records, errors = [], []
    if not path.exists():
        return records, errors
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except OSError as exc:
        return [], [f"party connection store unreadable: {exc.__class__.__name__}"]
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            if not isinstance(record, dict) or not record.get("id") or not record.get("received_at"):
                raise ValueError("missing party connection identity")
            records.append(record)
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"party connection line {line_no}: {exc}")
    return records, errors


def party_connection_snapshot(geography_id=None, data_mode="demo", history_limit=50):
    records, errors = read_connection_events()
    records = [r for r in records if r.get("type") == "party_connection"]
    if geography_id is not None:
        records = [r for r in records if r.get("geography_id") == str(geography_id)]
    current = {}
    workflow_events = {}
    rationale_events = {}
    counts = {status: 0 for status in sorted(CONNECTION_STATUSES)}
    for record in records:
        party_id = record.get("party_id")
        if record.get("operator_rationale"):
            rationale_events[party_id] = record
        if record.get("action") != "update_rationale":
            workflow_events[party_id] = record
    for party_id, rationale in rationale_events.items():
        base = workflow_events.get(party_id, rationale)
        combined = dict(base)
        combined["operator_rationale"] = rationale.get("operator_rationale", "")
        combined["rationale_event_id"] = rationale.get("id")
        combined["operator_rationale_updated_at"] = rationale.get("received_at")
        current[party_id] = combined
    for party_id, record in workflow_events.items():
        if party_id not in current:
            current[party_id] = record
    for record in current.values():
        counts[record.get("status", "suggested")] = counts.get(record.get("status", "suggested"), 0) + 1
    return {
        "schema_version": "nourishos.party_connections.v1",
        "generated_at": utc_now(),
        "geography_id": str(geography_id) if geography_id is not None else None,
        "connections": current,
        "counts": counts,
        "history": list(reversed(records))[:history_limit],
        "persistence": persistence_info(data_mode),
        "boundary": "Party connection status is self-reported operator workflow state only. Approval never sends contact, and introduction records never prove partner engagement or funding commitments automatically.",
        "errors": errors,
    }
