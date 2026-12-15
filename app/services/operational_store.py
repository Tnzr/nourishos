"""Minimal SQL persistence for append-only operational records.

The adapter intentionally stores the canonical JSON payload beside a small set of
indexed metadata columns. SQLite is supported for isolated development/tests;
PostgreSQL URLs are supported for pilot/production deployments through psycopg.
Database URLs and driver error details are never returned to API callers because
they may contain credentials.
"""
import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path
from threading import Lock
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
TABLE_RE = re.compile(r"^[a-z][a-z0-9_]{1,60}$")
WRITE_LOCK = Lock()
ENSURED_SCHEMAS = set()


class OperationalStoreError(Exception):
    """Sanitized operational-store failure safe to convert into a 503."""


def database_kind(database_url):
    url = (database_url or "").strip()
    if url.startswith("sqlite:///"):
        return "sqlite"
    if url.startswith("postgresql://") or url.startswith("postgres://"):
        return "postgresql"
    return "unsupported"


def _sqlite_path(database_url, create_parent=True):
    raw = database_url[len("sqlite:///"):]
    if raw == ":memory:":
        raise OperationalStoreError("sqlite memory URLs are unsupported across short-lived connections")
    path = Path(raw) if raw.startswith("/") else ROOT / raw
    if create_parent:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            try:
                fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                os.close(fd)
            except FileExistsError:
                pass
        os.chmod(path, 0o600)
    return str(path)


def _connect(database_url, kind, read_only=False):
    if kind == "sqlite":
        path = _sqlite_path(database_url, create_parent=not read_only)
        if read_only:
            encoded_path = quote(str(Path(path).resolve()), safe="/")
            return sqlite3.connect(f"file:{encoded_path}?mode=ro", uri=True)
        return sqlite3.connect(path)
    if kind == "postgresql":
        try:
            import psycopg
        except ImportError as exc:
            raise OperationalStoreError("postgresql driver unavailable") from exc
        return psycopg.connect(database_url, connect_timeout=10)
    raise OperationalStoreError("unsupported database URL scheme")


def _execute(conn, kind, sql, params=()):
    if kind == "postgresql":
        sql = sql.replace("?", "%s")
    return conn.execute(sql, params)


def _validate_table(table):
    if not TABLE_RE.match(table):
        raise OperationalStoreError("invalid operational table name")
    return table


def _schema_cache_key(database_url, kind, table):
    return (kind, hashlib.sha256(database_url.encode("utf-8")).hexdigest(), table)


def _index_name(table, column):
    digest = hashlib.sha256(table.encode("utf-8")).hexdigest()[:12]
    return f"idx_{digest}_{column}"


def _ensure_schema(conn, kind, table):
    table = _validate_table(table)
    if kind == "sqlite":
        sequence_column = "seq INTEGER PRIMARY KEY AUTOINCREMENT"
        identity_column = "id TEXT NOT NULL UNIQUE"
    else:
        sequence_column = "seq BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY"
        identity_column = "id TEXT NOT NULL UNIQUE"
    _execute(conn, kind, f"""
        CREATE TABLE IF NOT EXISTS {table} (
            {sequence_column},
            {identity_column},
            received_at TEXT NOT NULL,
            record_type TEXT NOT NULL,
            geography_id TEXT NOT NULL,
            payload TEXT NOT NULL
        )
    """)
    _execute(conn, kind, f"CREATE INDEX IF NOT EXISTS {_index_name(table, 'geography')} ON {table} (geography_id)")
    _execute(conn, kind, f"CREATE INDEX IF NOT EXISTS {_index_name(table, 'received_at')} ON {table} (received_at)")


def _table_exists(conn, kind, table):
    table = _validate_table(table)
    if kind == "sqlite":
        row = _execute(conn, kind, "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)).fetchone()
        return bool(row)
    row = _execute(conn, kind, "SELECT to_regclass(?)", (table,)).fetchone()
    return bool(row and row[0])


def append_record(database_url, table, record):
    """Append one validated record, creating the small operational schema if needed."""
    database_url = (database_url or "").strip()
    kind = database_kind(database_url)
    payload = json.dumps(record, ensure_ascii=False, separators=(",", ":"))
    values = (
        str(record.get("id") or ""),
        str(record.get("received_at") or record.get("ts") or ""),
        str(record.get("intake_type") or record.get("event_type") or record.get("type") or "record"),
        str(record.get("geography_id") or ""),
        payload,
    )
    if not all(values[:2]):
        raise OperationalStoreError("record missing identity or timestamp")
    try:
        with WRITE_LOCK:
            conn = _connect(database_url, kind)
            try:
                cache_key = _schema_cache_key(database_url, kind, table)
                if cache_key not in ENSURED_SCHEMAS:
                    _ensure_schema(conn, kind, table)
                    conn.commit()
                    ENSURED_SCHEMAS.add(cache_key)
                insert_sql = f"INSERT INTO {_validate_table(table)} (id, received_at, record_type, geography_id, payload) VALUES (?, ?, ?, ?, ?)"
                try:
                    _execute(conn, kind, insert_sql, values)
                except Exception:
                    conn.rollback()
                    _ensure_schema(conn, kind, table)
                    conn.commit()
                    ENSURED_SCHEMAS.add(cache_key)
                    _execute(conn, kind, insert_sql, values)
                conn.commit()
            finally:
                conn.close()
    except OperationalStoreError:
        raise
    except Exception as exc:
        raise OperationalStoreError(exc.__class__.__name__) from exc


def read_records(database_url, table, label="operational"):
    """Read all payload records in chronological order.

    Returns `(records, errors)` like the JSONL development fallback so callers
    can surface corruption without exposing backend details or credentials.
    """
    database_url = (database_url or "").strip()
    kind = database_kind(database_url)
    try:
        if kind == "sqlite" and not Path(_sqlite_path(database_url, create_parent=False)).exists():
            return [], []
        conn = _connect(database_url, kind, read_only=True)
        try:
            if not _table_exists(conn, kind, table):
                return [], []
            cursor = _execute(
                conn,
                kind,
                f"SELECT payload FROM {_validate_table(table)} ORDER BY seq",
            )
            rows = cursor.fetchall()
        finally:
            conn.close()
    except Exception as exc:
        return [], [f"{label} store unreadable: {exc.__class__.__name__}"]

    records, errors = [], []
    for row_no, row in enumerate(rows, 1):
        try:
            payload = row[0]
            record = json.loads(payload) if isinstance(payload, str) else payload
            if not isinstance(record, dict) or not record.get("id") or not (record.get("received_at") or record.get("ts")):
                raise ValueError("missing record identity")
            records.append(record)
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            errors.append(f"{label} row {row_no}: {exc}")
    return records, errors
