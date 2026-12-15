"""Campaign links and consented community-intake persistence.

QR/UTM links are deterministic and configurable. Intake writes use the SQL
operational store when configured and otherwise use a clearly labeled JSONL
development fallback. Store errors fail closed rather than silently diverging.
"""
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from app.services.operational_store import append_record, read_records

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INTAKE_PATH = ROOT / "data" / "runtime" / "community-intake.jsonl"
DEFAULT_CAMPAIGN_EVENTS_PATH = ROOT / "data" / "runtime" / "campaign-events.jsonl"
CAMPAIGN_PARAM_RE = re.compile(r"^[A-Za-z0-9_.:-]{1,120}$")
INTAKE_TABLE = "nourishos_community_intake"
CAMPAIGN_EVENTS_TABLE = "nourishos_campaign_events"
DISALLOWED_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
WRITE_LOCK = Lock()

INTAKE_TYPES = {
    "resident_need",
    "organizer_interest",
    "business_interest",
    "asset_report",
    "problem_report",
}
LANGUAGES = {"en", "es", "ht"}
PUBLIC_SMALL_CELL_THRESHOLD = 5


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def intake_path():
    return Path(os.getenv("INTAKE_ACTIVITY_PATH", str(DEFAULT_INTAKE_PATH)))


def campaign_event_path():
    return Path(os.getenv("CAMPAIGN_EVENTS_PATH", str(DEFAULT_CAMPAIGN_EVENTS_PATH)))


def database_configured():
    return bool((os.getenv("INTAKE_DATABASE_URL") or "").strip())


def write_enabled(data_mode="demo"):
    override = (os.getenv("INTAKE_WRITE") or "").strip().lower()
    if override:
        return override in {"1", "true", "yes", "on"}
    if database_configured():
        return True
    return data_mode == "demo"


def campaign_database_configured():
    return bool((os.getenv("CAMPAIGN_EVENTS_DATABASE_URL") or "").strip())


def campaign_write_enabled(data_mode="demo"):
    override = (os.getenv("CAMPAIGN_EVENTS_WRITE") or "").strip().lower()
    if override:
        return override in {"1", "true", "yes", "on"}
    if campaign_database_configured():
        return True
    return data_mode == "demo"


def campaign_persistence_info(data_mode="demo"):
    configured = campaign_database_configured()
    enabled = campaign_write_enabled(data_mode)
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
        "path": str(campaign_event_path()) if backend == "jsonl_development_fallback" else None,
        "boundary": "SQL operational store when configured, otherwise JSONL development fallback; scan events intentionally exclude IP, user agent and referrer.",
    }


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
        "path": str(intake_path()) if backend == "jsonl_development_fallback" else None,
        "boundary": "SQL operational store when configured, otherwise JSONL development fallback; not a security audit log.",
    }


def _append_query(url, params):
    parsed = urlparse(url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query.update({key: value for key, value in params.items() if value not in (None, "")})
    return urlunparse(parsed._replace(query=urlencode(query)))


def append_query_params(url, params):
    """Return url with safe query parameters merged for redirects and artifact links."""
    return _append_query(url, params)


def _validated_base_url(base):
    base = (base or "").strip().rstrip("/")
    parsed = urlparse(base)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return "http://localhost:8000"
    return base


def _safe_base_url(base_url):
    return _validated_base_url(os.getenv("PUBLIC_APP_BASE_URL") or base_url)


def _safe_api_base_url(base_url):
    return _validated_base_url(os.getenv("PUBLIC_API_BASE_URL") or base_url)


def campaign_metadata(geoid):
    return {
        "utm_source": "nourishos",
        "utm_medium": "qr",
        "utm_campaign": f"food_sovereignty_{geoid}",
        "utm_content": "personalized_flyer",
    }


def google_form_template():
    return (os.getenv("GOOGLE_FORMS_INTAKE_URL") or "").strip()


def qr_target_mode():
    return (os.getenv("CAMPAIGN_QR_TARGET") or "native_intake").strip().lower()


def build_campaign_links(geoid, base_url):
    """Build testable native and Google Forms pilot campaign targets.

    GOOGLE_FORMS_INTAKE_URL may be a prefilled-link template containing
    `{geoid}`, `{utm_source}`, `{utm_medium}`, `{utm_campaign}` or
    `{utm_content}`. That lets operators map Google Forms entry IDs without
    NourishOS hard-coding a form schema. If no template is configured, the
    native intake route remains the default QR target.
    """
    geoid = str(geoid)
    base = _safe_base_url(base_url)
    utm = campaign_metadata(geoid)
    native_plain = f"{base}/?view=intake&geoid={geoid}"
    native = _append_query(
        native_plain,
        {**utm, "intake": "1"},
    )
    template = google_form_template()
    google_url = None
    if template:
        values = {"geoid": geoid, **utm}
        try:
            google_url = template.format(**values)
        except (KeyError, IndexError, ValueError):
            google_url = template
        if template == google_url:
            google_url = _append_query(template, {"geoid": geoid, **utm})
    use_google = bool(google_url) and qr_target_mode() == "google_form"
    target = google_url if use_google else native
    api_base = _safe_api_base_url(base_url)
    scan_tracking_url = f"{api_base}/api/campaigns/{geoid}/scan"
    return {
        "schema_version": "nourishos.campaign_links.v1",
        "campaign_id": utm["utm_campaign"],
        "geography_id": geoid,
        "native_intake_url": native,
        "google_form_url": google_url,
        "google_form_configured": bool(google_url),
        "qr_target_type": "google_form" if use_google else "native_intake",
        "qr_target_url": target,
        "scan_tracking_url": scan_tracking_url,
        "human_readable_fallback_url": native_plain,
        "utm": utm,
        "configuration_note": (
            "Set GOOGLE_FORMS_INTAKE_URL to a prefilled Google Forms link template and "
            "CAMPAIGN_QR_TARGET=google_form for a Forms pilot; otherwise QR codes use the native intake."
        ),
        "review_boundary": "QR targets must be tested before print; NourishOS never auto-submits forms.",
    }


def validate_campaign_value(value):
    if value in (None, ""):
        return ""
    value = str(value).strip()
    if len(value) > 120 or not CAMPAIGN_PARAM_RE.match(value):
        raise ValueError("campaign metadata values must be 1-120 chars using letters, numbers, _, ., : or -")
    return value


def validate_intake(payload):
    if not isinstance(payload, dict):
        raise ValueError("intake payload must be an object")
    geography_id = str(payload.get("geography_id") or "").strip()
    if not (len(geography_id) == 11 and geography_id.isdigit()):
        raise ValueError("geography_id must be an 11-digit tract GEOID string")
    intake_type = str(payload.get("intake_type") or "").strip()
    if intake_type not in INTAKE_TYPES:
        raise ValueError("unsupported intake_type")
    language = str(payload.get("language") or "en").strip().lower()
    if language not in LANGUAGES:
        raise ValueError("unsupported language")
    message = str(payload.get("message") or "").strip()
    if not 10 <= len(message) <= 1200 or DISALLOWED_CONTROL_RE.search(message):
        raise ValueError("message must be 10-1200 printable characters")
    consent = payload.get("consent_to_use") is True
    if not consent:
        raise ValueError("consent_to_use must be true")
    contact_permission = payload.get("contact_permission") is True
    contact = str(payload.get("contact") or "").strip()
    if len(contact) > 160 or DISALLOWED_CONTROL_RE.search(contact) or "\n" in contact or "\r" in contact or "\t" in contact:
        raise ValueError("contact must be at most 160 printable characters")
    if contact and not contact_permission:
        raise ValueError("contact may only be stored when contact_permission is true")
    if contact_permission and not contact:
        raise ValueError("contact is required when contact_permission is true")
    community_role = str(payload.get("community_role") or "").strip()
    if len(community_role) > 120 or DISALLOWED_CONTROL_RE.search(community_role) or "\n" in community_role or "\r" in community_role or "\t" in community_role:
        raise ValueError("community_role must be at most 120 printable characters")

    raw_campaign = payload.get("campaign") or {}
    if not isinstance(raw_campaign, dict):
        raise ValueError("campaign must be an object")
    campaign = {}
    for key in ("utm_source", "utm_medium", "utm_campaign", "utm_content"):
        cleaned = validate_campaign_value(raw_campaign.get(key, ""))
        if cleaned:
            campaign[key] = cleaned

    return {
        "schema_version": "nourishos.community_intake.v1",
        "id": str(uuid.uuid4()),
        "received_at": utc_now(),
        "review_state": "unreviewed",
        "geography_id": geography_id,
        "intake_type": intake_type,
        "language": language,
        "message": message,
        "community_role": community_role or None,
        "contact": contact or None,
        "contact_permission": contact_permission,
        "consent_to_use": True,
        "campaign": campaign,
    }


def append_intake(payload):
    record = validate_intake(payload)
    if database_configured():
        append_record(os.environ["INTAKE_DATABASE_URL"], INTAKE_TABLE, record)
        return record
    path = intake_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with WRITE_LOCK:
        if path.exists():
            os.chmod(path, 0o600)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    return record


def read_intake():
    if database_configured():
        return read_records(os.environ["INTAKE_DATABASE_URL"], INTAKE_TABLE, label="intake")
    path = intake_path()
    records, errors = [], []
    if not path.exists():
        return records, errors
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except OSError as exc:
        return [], [f"intake store unreadable: {exc.__class__.__name__}"]
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            if not isinstance(record, dict) or not record.get("id") or not record.get("received_at"):
                raise ValueError("missing intake identity")
            records.append(record)
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"intake line {line_no}: {exc}")
    return records, errors


def intake_summary(geoid=None):
    records, errors = read_intake()
    if geoid:
        records = [record for record in records if record.get("geography_id") == str(geoid)]
    by_type = {}
    by_language = {}
    by_state = {}
    latest = None
    for record in records:
        by_type[record.get("intake_type", "unknown")] = by_type.get(record.get("intake_type", "unknown"), 0) + 1
        by_language[record.get("language", "unknown")] = by_language.get(record.get("language", "unknown"), 0) + 1
        by_state[record.get("review_state", "unknown")] = by_state.get(record.get("review_state", "unknown"), 0) + 1
        ts = record.get("received_at")
        if ts and (latest is None or ts > latest):
            latest = ts
    total = len(records)
    total_small_cell = 0 < total < PUBLIC_SMALL_CELL_THRESHOLD
    dimension_small_cell = any(
        count < PUBLIC_SMALL_CELL_THRESHOLD
        for counts in (by_type, by_language, by_state)
        for count in counts.values()
    )
    small_cell_suppressed = total_small_cell or dimension_small_cell

    def public_counts(counts):
        if total_small_cell or any(count < PUBLIC_SMALL_CELL_THRESHOLD for count in counts.values()):
            return {}
        return counts

    return {
        "schema_version": "nourishos.community_intake_summary.v1",
        "geography_id": str(geoid) if geoid else None,
        "total": total,
        "by_type": public_counts(by_type),
        "by_language": public_counts(by_language),
        "by_review_state": public_counts(by_state),
        "latest_received_date": latest[:10] if latest and not small_cell_suppressed else None,
        "small_cell_threshold": PUBLIC_SMALL_CELL_THRESHOLD,
        "small_cell_suppressed": small_cell_suppressed,
        "contains_free_text_or_contact": False,
        "privacy_note": "Aggregate counts only; free-text responses, contact fields and small-cell metadata are not exposed by this endpoint.",
        "errors": errors,
    }


def append_campaign_event(geoid, target_type):
    """Append a minimal scan event. No IP, user agent, referrer or identity."""
    geoid = str(geoid)
    if not (len(geoid) == 11 and geoid.isdigit()):
        raise ValueError("geoid must be an 11-digit tract GEOID string")
    if target_type not in {"native_intake", "google_form"}:
        raise ValueError("unsupported scan target type")
    utm = campaign_metadata(geoid)
    record = {
        "schema_version": "nourishos.campaign_event.v1",
        "id": str(uuid.uuid4()),
        "received_at": utc_now(),
        "event_type": "qr_scan",
        "geography_id": geoid,
        "campaign_id": utm["utm_campaign"],
        "target_type": target_type,
        "utm": utm,
    }
    if campaign_database_configured():
        append_record(os.environ["CAMPAIGN_EVENTS_DATABASE_URL"], CAMPAIGN_EVENTS_TABLE, record)
        return record
    path = campaign_event_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with WRITE_LOCK:
        if path.exists():
            os.chmod(path, 0o600)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    return record


def read_campaign_events():
    if campaign_database_configured():
        return read_records(os.environ["CAMPAIGN_EVENTS_DATABASE_URL"], CAMPAIGN_EVENTS_TABLE, label="campaign event")
    path = campaign_event_path()
    records, errors = [], []
    if not path.exists():
        return records, errors
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except OSError as exc:
        return [], [f"campaign event store unreadable: {exc.__class__.__name__}"]
    for line_no, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            if not isinstance(record, dict) or not record.get("id") or not record.get("received_at"):
                raise ValueError("missing campaign event identity")
            records.append(record)
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"campaign event line {line_no}: {exc}")
    return records, errors


def campaign_analytics(geoid, data_mode="demo"):
    geoid = str(geoid)
    utm = campaign_metadata(geoid)
    campaign_id = utm["utm_campaign"]
    scan_records, scan_errors = read_campaign_events()
    scans = [r for r in scan_records if r.get("campaign_id") == campaign_id and r.get("event_type") == "qr_scan"]
    intake_records, intake_errors = read_intake()
    intakes = [
        r for r in intake_records
        if r.get("geography_id") == geoid and (r.get("campaign") or {}).get("utm_campaign") == campaign_id
    ]

    scans_by_target = {}
    for record in scans:
        key = record.get("target_type", "unknown")
        scans_by_target[key] = scans_by_target.get(key, 0) + 1

    intake_by_medium = {}
    for record in intakes:
        key = (record.get("campaign") or {}).get("utm_medium", "unattributed") or "unattributed"
        intake_by_medium[key] = intake_by_medium.get(key, 0) + 1

    def public_counts(counts):
        if any(count < PUBLIC_SMALL_CELL_THRESHOLD for count in counts.values()):
            return {}
        return counts

    scan_total = len(scans)
    native_scan_total = scans_by_target.get("native_intake", 0)
    intake_total = len(intakes)
    qr_intake_total = sum(
        1
        for record in intakes
        if (record.get("campaign") or {}).get("utm_medium") == "qr"
    )
    small_cell_suppressed = any(
        count < PUBLIC_SMALL_CELL_THRESHOLD
        for counts in (scans_by_target, intake_by_medium)
        for count in counts.values()
    ) or 0 < intake_total < PUBLIC_SMALL_CELL_THRESHOLD
    conversion_rate = None
    intake_mediums_small_cell_safe = all(
        count >= PUBLIC_SMALL_CELL_THRESHOLD for count in intake_by_medium.values()
    )
    if (
        native_scan_total >= PUBLIC_SMALL_CELL_THRESHOLD
        and qr_intake_total >= PUBLIC_SMALL_CELL_THRESHOLD
        and intake_mediums_small_cell_safe
    ):
        conversion_rate = round((qr_intake_total / native_scan_total) * 100, 1)

    return {
        "schema_version": "nourishos.campaign_analytics.v1",
        "geography_id": geoid,
        "campaign_id": campaign_id,
        "scan_events_total": scan_total,
        "scan_events_by_target": scans_by_target,
        "intake_events_total": intake_total,
        "intake_by_medium": public_counts(intake_by_medium),
        "scan_to_intake_conversion_rate_pct": conversion_rate,
        "conversion_scope": "native_intake_qr_scans_to_native_intake_qr_submissions",
        "small_cell_threshold": PUBLIC_SMALL_CELL_THRESHOLD,
        "small_cell_suppressed": small_cell_suppressed,
        "privacy_note": "Scan events contain no IP, user agent, referrer or identity. Conversion compares native-intake QR scans with native submissions carrying utm_medium=qr; Google Forms responses and outreach-packet clicks are not counted as QR conversions. Intake medium breakdowns and conversion rates are suppressed until every visible intake cohort has enough reports.",
        "persistence": campaign_persistence_info(data_mode),
        "errors": scan_errors + intake_errors,
    }
