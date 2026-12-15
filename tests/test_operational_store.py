import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest

from app.services.operational_store import OperationalStoreError, append_record, read_records


def _record(record_id, ts="2026-12-14T00:00:00Z"):
    return {
        "id": record_id,
        "received_at": ts,
        "type": "note",
        "geography_id": "12086011408",
        "text": record_id,
    }


def test_sqlite_store_preserves_insertion_order_when_timestamps_tie(tmp_path):
    url = "sqlite:///" + str(tmp_path / "operational.db")
    append_record(url, "nourishos_test_records", _record("second-lexically"))
    append_record(url, "nourishos_test_records", _record("first-lexically"))

    records, errors = read_records(url, "nourishos_test_records")

    assert errors == []
    assert [record["id"] for record in records] == ["second-lexically", "first-lexically"]

    import stat
    assert stat.S_IMODE((tmp_path / "operational.db").stat().st_mode) == 0o600


def test_sqlite_read_before_first_write_is_empty_without_creating_schema(tmp_path):
    db_path = tmp_path / "operational.db"
    url = "sqlite:///" + str(db_path)

    assert read_records(url, "nourishos_test_records") == ([], [])

    import sqlite3
    assert not db_path.exists()


def test_sqlite_memory_urls_fail_closed(tmp_path):
    with pytest.raises(OperationalStoreError):
        append_record("sqlite:///:memory:", "nourishos_test_records", _record("memory"))

def test_sqlite_url_surrounding_whitespace_is_normalized(tmp_path):
    url = "sqlite:///" + str(tmp_path / "operational.db")
    append_record("  " + url + "  ", "nourishos_test_records", _record("whitespace"))

    records, errors = read_records("  " + url + "  ", "nourishos_test_records")

    assert errors == []
    assert [record["id"] for record in records] == ["whitespace"]

def test_sqlite_readonly_snapshot_can_be_read(tmp_path):
    db_path = tmp_path / "operational.db"
    url = "sqlite:///" + str(db_path)
    append_record(url, "nourishos_test_records", _record("snapshot"))

    import os
    os.chmod(db_path, 0o400)
    os.chmod(tmp_path, 0o500)
    try:
        records, errors = read_records(url, "nourishos_test_records")
    finally:
        os.chmod(tmp_path, 0o700)
        os.chmod(db_path, 0o600)

    assert errors == []
    assert [record["id"] for record in records] == ["snapshot"]

