"""Live smart-roadmap assembly, activity persistence and Sentinel inspection.

The YAML file is the canonical structural source. Operational progress is an
append-only activity stream overlaid at read time, so agents can report progress
without rewriting roadmap structure. JSONL is an explicit development fallback;
it is not a production system of record.
"""
import hmac
import json
import math
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from urllib.parse import urlparse

import yaml

from app.services.operational_store import append_record, read_records

ROOT = Path(__file__).resolve().parents[2]
ROADMAP_PATH = ROOT / "roadmap" / "nourishos-agentic-roadmap.yaml"
DEFAULT_ACTIVITY_PATH = ROOT / "data" / "runtime" / "roadmap-activity.jsonl"
ROADMAP_ACTIVITY_TABLE = "nourishos_roadmap_activity"

STATUSES = {"complete", "in_progress", "planned", "blocked"}
EXIT_STATUSES = {"validated", "in_progress", "not_started", "blocked"}
TYPE_RE = re.compile(r"^[a-z0-9][a-z0-9_.-]{1,79}$")
WRITE_LOCK = Lock()
RATE_LOCK = Lock()
REQUEST_TIMES = {}
MAX_DETAILS_BYTES = 4096


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def activity_path():
    return Path(os.getenv("ROADMAP_ACTIVITY_PATH", str(DEFAULT_ACTIVITY_PATH)))


def database_configured():
    return bool((os.getenv("ROADMAP_DATABASE_URL") or "").strip())


def write_enabled(data_mode="demo"):
    override = (os.getenv("ROADMAP_ACTIVITY_WRITE") or "").strip().lower()
    if override:
        return override in {"1", "true", "yes", "on"}
    if database_configured():
        return True
    return data_mode == "demo"


def operator_token():
    return (os.getenv("ROADMAP_OPERATOR_TOKEN") or "").strip()


def operator_token_configured():
    return bool(operator_token())


def write_requires_operator_token(event_type):
    # Generic notes are harmless in the local demo when no operator token exists.
    # State/approval/progress events always require an operator credential.
    return operator_token_configured() or event_type.strip().lower() != "note"


def valid_operator_token(authorization_header):
    configured = operator_token()
    if not configured or not authorization_header:
        return False
    parts = authorization_header.split(None, 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return False
    presented = parts[1].strip()
    return bool(presented) and hmac.compare_digest(presented.encode("utf-8"), configured.encode("utf-8"))


def empty_roadmap_document():
    return {
        "topic": "NourishOS Smart Agentic Roadmap",
        "version": "unavailable",
        "canonical_source": "roadmap/nourishos-agentic-roadmap.yaml",
        "principles": [],
        "nodes": [],
        "edges": [],
        "readiness_gates": [],
        "activity_model": {},
    }


def load_roadmap():
    try:
        doc = yaml.safe_load(ROADMAP_PATH.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        summary = str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__
        return empty_roadmap_document(), [f"canonical source unreadable or invalid YAML: {summary}"]
    if not isinstance(doc, dict):
        return empty_roadmap_document(), ["canonical source must be a YAML mapping"]
    try:
        from scripts.render_agentic_roadmap import validate_errors
        errors = validate_errors(doc)
    except Exception as exc:  # validation must not make the API unreadable
        errors = [f"validator unavailable: {exc.__class__.__name__}"]
    return doc, errors


def _bad_detail(message):
    raise ValueError(f"invalid details: {message}")


def validate_detail_value(value, path="details", depth=0):
    if depth > 5:
        _bad_detail(f"{path} exceeds maximum depth")
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, str):
        if "\x00" in value:
            _bad_detail(f"{path} contains a null byte")
        if len(value) > 1000:
            _bad_detail(f"{path} string exceeds 1000 characters")
        return
    if isinstance(value, int):
        if abs(value) > 10**15:
            _bad_detail(f"{path} integer is too large")
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            _bad_detail(f"{path} must be finite")
        return
    if isinstance(value, list):
        if len(value) > 100:
            _bad_detail(f"{path} has more than 100 items")
        for idx, item in enumerate(value):
            validate_detail_value(item, f"{path}[{idx}]", depth + 1)
        return
    if isinstance(value, dict):
        if len(value) > 100:
            _bad_detail(f"{path} has more than 100 keys")
        for key, item in value.items():
            if not isinstance(key, str):
                _bad_detail(f"{path} has a non-string key")
            if "\x00" in key or len(key) > 80:
                _bad_detail(f"{path} has an invalid key")
            validate_detail_value(item, f"{path}.{key}", depth + 1)
        return
    _bad_detail(f"{path} has unsupported type {type(value).__name__}")


def validate_details(details):
    if not isinstance(details, dict):
        raise ValueError("details must be an object")
    validate_detail_value(details)
    encoded = json.dumps(details, ensure_ascii=False, separators=(",", ":"))
    if len(encoded.encode("utf-8")) > MAX_DETAILS_BYTES:
        raise ValueError(f"details exceed {MAX_DETAILS_BYTES} bytes")
    return details


def validate_node_status_details(details):
    allowed = {"status", "scaffold_pct", "exit_status", "evidence_text", "evidence_url", "note"}
    unknown = sorted(set(details) - allowed)
    if unknown:
        raise ValueError(f"node_status details contain unsupported keys: {', '.join(unknown)}")
    if not ({"status", "scaffold_pct", "exit_status"} & set(details)):
        raise ValueError("node_status requires status, scaffold_pct or exit_status")
    if "status" in details and details["status"] not in STATUSES:
        raise ValueError("status must be complete, in_progress, planned or blocked")
    if "exit_status" in details and details["exit_status"] not in EXIT_STATUSES:
        raise ValueError("exit_status must be validated, in_progress, not_started or blocked")
    if "scaffold_pct" in details:
        pct = details["scaffold_pct"]
        if not isinstance(pct, int) or isinstance(pct, bool) or not 0 <= pct <= 100:
            raise ValueError("scaffold_pct must be an integer from 0 to 100")


def read_activity(limit=None):
    if database_configured():
        events, errors = read_records(os.environ["ROADMAP_DATABASE_URL"], ROADMAP_ACTIVITY_TABLE, label="activity")
        if limit is not None:
            events = events[-limit:] if limit > 0 else []
        return events, errors
    path = activity_path()
    events, errors = [], []
    if not path.exists():
        return events, errors
    try:
        # JSONL records are LF-delimited; splitlines() would corrupt valid in-string U+2028/U+2029 separators.
        lines = path.read_text(encoding="utf-8").split("\n")
        if limit is not None:
            lines = lines[-limit:] if limit > 0 else []
    except OSError as exc:
        return [], [f"activity store unreadable: {exc.__class__.__name__}"]
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
            if not isinstance(event, dict) or not event.get("id") or not event.get("ts"):
                raise ValueError("missing event identity")
            events.append(event)
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"activity line {line_no}: {exc}")
    return events, errors


def append_activity(event_type, node, actor, text, details):
    event_type = event_type.strip().lower()
    node = (node or "").strip()
    actor = actor.strip()
    text = text.strip()
    if not TYPE_RE.match(event_type):
        raise ValueError("type must be a lowercase dotted/slug identifier")
    if not actor or len(actor) > 120:
        raise ValueError("actor is required and must be at most 120 characters")
    if not text or len(text) > 1000 or "\x00" in text:
        raise ValueError("text is required, printable and at most 1000 characters")
    validate_details(details)
    doc, validation_errors = load_roadmap()
    ids = {item.get("id") for item in doc.get("nodes") or []}
    if node and node not in ids:
        raise ValueError(f"unknown roadmap node {node}")
    if validation_errors:
        raise ValueError("canonical roadmap is invalid; fix YAML before appending activity")
    if event_type == "node_status":
        if not node:
            raise ValueError("node_status requires a node")
        validate_node_status_details(details)

    event = {
        "schema_version": "nourishos.roadmap_activity.v1",
        "id": str(uuid.uuid4()),
        "ts": utc_now(),
        "type": event_type,
        "node": node,
        "actor": actor,
        "text": text,
        "details": details,
    }
    if database_configured():
        append_record(os.environ["ROADMAP_DATABASE_URL"], ROADMAP_ACTIVITY_TABLE, event)
        return event
    path = activity_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with WRITE_LOCK:
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n")
    return event


def rate_limit(client_key, limit=30, bucket="write"):
    import time
    now = time.monotonic()
    with RATE_LOCK:
        times = REQUEST_TIMES.setdefault((bucket, client_key), [])
        while times and now - times[0] > 60:
            times.pop(0)
        if len(times) >= limit:
            return False
        times.append(now)
        if len(REQUEST_TIMES) > 5000:
            REQUEST_TIMES.pop(next(iter(REQUEST_TIMES)), None)
    return True


def local_evidence_exists(url):
    if not url or urlparse(url).scheme or url.startswith("#"):
        return None
    try:
        candidate = (ROOT / url).resolve()
        candidate.relative_to(ROOT)
    except (OSError, ValueError):
        return False
    return candidate.exists()


def compute_nodes(doc, events):
    overlays = {}
    latest = {}
    counts = {}
    for event in events:
        node = event.get("node")
        if node:
            counts[node] = counts.get(node, 0) + 1
            latest[node] = event
        if event.get("type") == "node_status" and node:
            current = overlays.setdefault(node, {})
            for key in ["status", "scaffold_pct", "exit_status"]:
                if key in (event.get("details") or {}):
                    current[key] = event["details"][key]

    computed = []
    for raw in doc.get("nodes") or []:
        node = dict(raw)
        node_id = node.get("id")
        overlay = overlays.get(node_id, {})
        evidence = []
        measured_count = 0
        missing_measured = 0
        for item in raw.get("evidence") or []:
            ev = dict(item)
            exists = local_evidence_exists(ev.get("url"))
            ev["local_exists"] = exists
            if ev.get("label") == "Measured":
                measured_count += 1
                if exists is False:
                    missing_measured += 1
            evidence.append(ev)
        node["evidence"] = evidence
        node["effective_status"] = overlay.get("status", node.get("status"))
        node["effective_scaffold_pct"] = overlay.get("scaffold_pct", node.get("scaffold_pct"))
        node["effective_exit_status"] = overlay.get("exit_status", node.get("exit_status"))
        node["progress_source"] = "activity_overlay" if overlay else "canonical_yaml"
        node["activity_count"] = counts.get(node_id, 0)
        node["last_activity"] = latest.get(node_id)
        node["computed"] = {
            "measured_evidence_count": measured_count,
            "missing_measured_local_evidence_count": missing_measured,
            "overlaid_fields": sorted(overlay),
        }
        computed.append(node)
    return computed


def _has_event(events, event_type, node=""):
    return any(e.get("type") == event_type and (not node or e.get("node") == node) for e in events)


def evaluate_readiness(doc, events, base_critical_count=0):
    """Project-specific gate evaluation.

    Gates are intentionally conservative: only explicit activity evidence or
    completed roadmap capabilities count. Absence of evidence never becomes a
    pass merely because a hackathon artifact exists.
    """
    checks = {
        "pilot-launch": {
            "Live or explicitly frozen data mode documented": (True, "API health labels demo/live mode."),
            "Pilot geography and partner roles agreed": (_has_event(events, "pilot_partner_agreed"), "Requires pilot_partner_agreed activity."),
            "Intake consent language reviewed": (_has_event(events, "consent_reviewed"), "Requires consent_reviewed activity."),
            "Sentinel has no critical findings": (base_critical_count == 0, "Computed from non-gate Sentinel findings."),
        },
        "public-campaign": {
            "Human-approved creative and copy": (_has_event(events, "creative_approved"), "Requires creative_approved activity."),
            "QR targets tested": (_has_event(events, "qr_target_tested"), "Requires qr_target_tested activity."),
            "Forms ownership and consent verified": (_has_event(events, "forms_verified"), "Requires forms_verified activity."),
            "Opt-out and correction channels active": (_has_event(events, "opt_out_channel_active"), "Requires opt_out_channel_active activity."),
        },
        "external-outreach": {
            "Verified contact directory": (_has_event(events, "contact_directory_verified"), "Requires contact_directory_verified activity."),
            "Outreach approval console active": (_has_event(events, "approval_console_active"), "Requires approval_console_active activity."),
            "Deliverability controls configured": (_has_event(events, "deliverability_configured"), "Requires deliverability_configured activity."),
            "Audit logging enabled": (_has_event(events, "audit_logging_enabled"), "Requires audit_logging_enabled activity."),
        },
        "grant-submission": {
            "Eligible lead applicant confirms role": (_has_event(events, "grant_applicant_confirmed"), "Requires grant_applicant_confirmed activity."),
            "Evidence citations reviewed": (_has_event(events, "grant_evidence_reviewed"), "Requires grant_evidence_reviewed activity."),
            "Budget and evaluation plan approved by partners": (_has_event(events, "grant_budget_approved"), "Requires grant_budget_approved activity."),
            "No fabricated commitments or outcomes": (_has_event(events, "grant_integrity_reviewed"), "Requires grant_integrity_reviewed human-review activity."),
        },
    }
    out = []
    for gate in doc.get("readiness_gates") or []:
        gate_id = gate.get("id")
        items = []
        gate_checks = checks.get(gate_id) or {}
        for required in gate.get("required_evidence") or []:
            met, rationale = gate_checks.get(required, (False, "No automated evidence check is defined."))
            items.append({"text": required, "met": met, "rationale": rationale})
        met_count = sum(1 for item in items if item["met"])
        status = "ready" if items and met_count == len(items) else ("partial" if met_count else "blocked")
        out.append({
            "id": gate_id,
            "canonical_status": gate.get("status"),
            "status": status,
            "met_count": met_count,
            "total_count": len(items),
            "required_evidence": items,
        })
    return out


def build_sentinel(doc, validation_errors, nodes, gates, activity_errors, data_mode):
    findings = []
    for error in validation_errors:
        findings.append({"severity": "critical", "code": "canonical_schema", "message": error,
                         "recommendation": "Fix the canonical YAML before relying on roadmap state."})
    for error in activity_errors:
        findings.append({"severity": "critical", "code": "activity_store", "message": error,
                         "recommendation": "Inspect the configured activity store and remove or repair malformed records."})
    if data_mode != "demo" and not database_configured():
        findings.append({"severity": "critical", "code": "unsafe_fallback_persistence",
                         "message": "Live mode is using the JSONL development fallback for roadmap activity.",
                         "recommendation": "Configure database-backed append-only activity or keep writes disabled."})
    for node in nodes:
        measured = node["computed"]["measured_evidence_count"]
        missing = node["computed"]["missing_measured_local_evidence_count"]
        if missing:
            severity = "critical" if node["effective_status"] == "complete" else "warning"
            findings.append({"severity": severity, "code": "missing_measured_evidence", "node": node["id"],
                             "message": f"{missing} measured local evidence file(s) are missing for {node['title']}.",
                             "recommendation": "Restore the artifact or downgrade the evidence/status."})
        if node["effective_status"] == "complete" and measured == 0:
            findings.append({"severity": "warning", "code": "complete_without_measured_evidence", "node": node["id"],
                             "message": f"{node['title']} is complete without measured evidence.",
                             "recommendation": "Attach measured evidence or return the node to in_progress."})
    for gate in gates:
        if gate["status"] != "ready":
            findings.append({"severity": "warning", "code": "readiness_gate_blocked", "gate": gate["id"],
                             "message": f"Gate {gate['id']} is {gate['status']} ({gate['met_count']}/{gate['total_count']} checks met).",
                             "recommendation": "Complete the missing required evidence before launch."})
    counts = {"critical": 0, "warning": 0, "info": 0}
    for finding in findings:
        counts[finding["severity"]] = counts.get(finding["severity"], 0) + 1
    return {"generated_at": utc_now(), "read_only": True, "counts": counts, "findings": findings}


def persistence_info(data_mode):
    path = activity_path()
    try:
        display_path = str(path.resolve().relative_to(ROOT))
    except (OSError, ValueError):
        display_path = "external runtime path"
    configured = database_configured()
    enabled = write_enabled(data_mode)
    sql_backend = configured
    return {
        "mode": "sql_operational_store" if sql_backend else ("jsonl_development_fallback" if enabled else "disabled"),
        "label": "SQL operational store" if sql_backend else "JSONL development fallback (not a production system of record)",
        "path": None if sql_backend else display_path,
        "write_enabled": enabled,
        "operator_token_configured": operator_token_configured(),
        "database_configured": configured,
        "fail_closed_when_database_configured": False,
    }


def build_roadmap(data_mode="demo", activity_limit=100):
    doc, validation_errors = load_roadmap()
    events, activity_errors = read_activity()
    nodes = compute_nodes(doc, events)
    base = build_sentinel(doc, validation_errors, nodes, [], activity_errors, data_mode)
    gates = evaluate_readiness(doc, events, base["counts"].get("critical", 0))
    sentinel = build_sentinel(doc, validation_errors, nodes, gates, activity_errors, data_mode)
    newest = list(reversed(events))[:activity_limit]
    return {
        "schema_version": "nourishos.smart_roadmap.v1",
        "generated_at": utc_now(),
        "topic": doc.get("topic"),
        "version": doc.get("version"),
        "canonical_source": doc.get("canonical_source"),
        "principles": doc.get("principles") or [],
        "data_mode": data_mode,
        "nodes": nodes,
        "edges": doc.get("edges") or [],
        "readiness_gates": gates,
        "activity": {
            "events": newest,
            "count": len(events),
            "errors": activity_errors,
            "persistence": persistence_info(data_mode),
        },
        "activity_model": doc.get("activity_model") or {},
        "sentinel": sentinel,
    }
