"""Load the frozen Miami-Dade scored extract into Snowflake for the hackathon demo.

This creates a small RAW -> FEATURES -> APP path that mirrors the medallion
contract closely enough for the prototype. All extract values are loaded as
strings because the application already treats missing values explicitly and
coerces numerics at the API boundary. GEOIDs remain strings end to end.

Required environment:
  SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, and either SNOWFLAKE_PAT or SNOWFLAKE_PASSWORD
Optional:
  SNOWFLAKE_ROLE, SNOWFLAKE_WAREHOUSE, SNOWFLAKE_DATABASE (default NOURISHOS)
"""
import csv
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCORES_CSV = ROOT / "data" / "processed" / "tract_scores.csv"
REGISTRY_JSON = ROOT / "data" / "sample" / "source_registry.json"
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def require_identifier(value, kind):
    if not IDENT.match(value or ""):
        raise ValueError(f"Unsafe Snowflake {kind}: {value!r}")
    return value.upper()


def connect():
    import snowflake.connector

    kwargs = {
        "account": os.environ["SNOWFLAKE_ACCOUNT"],
        "user": os.environ["SNOWFLAKE_USER"],
        "role": os.getenv("SNOWFLAKE_ROLE") or None,
        "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE") or None,
        "login_timeout": int(os.getenv("SNOWFLAKE_LOGIN_TIMEOUT", "30")),
    }
    if os.getenv("SNOWFLAKE_PAT"):
        kwargs["token"] = os.environ["SNOWFLAKE_PAT"]
        kwargs["authenticator"] = "programmatic_access_token"
    else:
        kwargs["password"] = os.environ["SNOWFLAKE_PASSWORD"]
    return snowflake.connector.connect(**kwargs)


def table_exists(cur, database, schema, table):
    cur.execute(
        f"SELECT COUNT(*) FROM {database}.INFORMATION_SCHEMA.TABLES "
        "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s",
        (schema.upper(), table.upper()))
    return cur.fetchone()[0] > 0


def main():
    replace_demo = "--replace-demo" in sys.argv
    database = require_identifier(os.getenv("SNOWFLAKE_DATABASE", "NOURISHOS"), "database name")
    rows = list(csv.DictReader(SCORES_CSV.open(encoding="utf-8")))
    if not rows:
        raise SystemExit("No scored rows found; run scripts/score_indicators.py first")
    columns = list(rows[0].keys())
    for col in columns:
        require_identifier(col, "column name")

    registry = json.loads(REGISTRY_JSON.read_text(encoding="utf-8")) if REGISTRY_JSON.exists() else []
    registry_columns = sorted({k for row in registry for k in row.keys()}) or ["source_id"]
    for col in registry_columns:
        require_identifier(col, "source-registry column name")

    conn = connect()
    cur = conn.cursor()
    try:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {database}.RAW")
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {database}.FEATURES")
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {database}.APP")
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {database}.META")

        protected = [
            table_exists(cur, database, "RAW", "PUBLIC_TRACT_SCORES"),
            table_exists(cur, database, "FEATURES", "GEOGRAPHY_FOOD_SYSTEM"),
            table_exists(cur, database, "META", "SOURCE_REGISTRY"),
        ]
        if any(protected) and not replace_demo:
            raise RuntimeError(
                "NourishOS Snowflake tables already exist; refusing to overwrite possible live data. "
                "Re-run with --replace-demo only when intentionally replacing the hackathon fixture.")

        create_raw = "CREATE OR REPLACE TABLE" if replace_demo else "CREATE TABLE"
        create_feature = "CREATE OR REPLACE TABLE" if replace_demo else "CREATE TABLE"
        create_registry = "CREATE OR REPLACE TABLE" if replace_demo else "CREATE TABLE"

        col_sql = ", ".join(f"{c.upper()} STRING" for c in columns)
        cur.execute(f"{create_raw} {database}.RAW.PUBLIC_TRACT_SCORES ({col_sql})")
        insert_sql = (
            f"INSERT INTO {database}.RAW.PUBLIC_TRACT_SCORES "
            f"({', '.join(c.upper() for c in columns)}) VALUES "
            f"({', '.join(['%s'] * len(columns))})"
        )
        batch_size = 100
        for start in range(0, len(rows), batch_size):
            batch = rows[start:start + batch_size]
            cur.executemany(insert_sql, [[r.get(c) for c in columns] for r in batch])

        cur.execute(
            f"{create_feature} {database}.FEATURES.GEOGRAPHY_FOOD_SYSTEM AS "
            f"SELECT * FROM {database}.RAW.PUBLIC_TRACT_SCORES"
        )

        reg_sql = ", ".join(f"{c.upper()} STRING" for c in registry_columns)
        cur.execute(f"{create_registry} {database}.META.SOURCE_REGISTRY ({reg_sql})")
        if registry:
            reg_insert = (
                f"INSERT INTO {database}.META.SOURCE_REGISTRY "
                f"({', '.join(c.upper() for c in registry_columns)}) VALUES "
                f"({', '.join(['%s'] * len(registry_columns))})"
            )
            cur.executemany(reg_insert, [[str(r.get(c, "")) for c in registry_columns] for r in registry])

        cur.execute(
            f"CREATE OR REPLACE VIEW {database}.APP.V_GEOGRAPHY_SCORES AS "
            f"SELECT * FROM {database}.FEATURES.GEOGRAPHY_FOOD_SYSTEM"
        )
        cur.execute(
            f"CREATE OR REPLACE VIEW {database}.APP.V_SOURCE_REGISTRY AS "
            f"SELECT * FROM {database}.META.SOURCE_REGISTRY"
        )
        count = cur.execute(f"SELECT COUNT(*) FROM {database}.APP.V_GEOGRAPHY_SCORES").fetchone()[0]
        affordability = cur.execute(
            f"SELECT COUNT(*) FROM {database}.APP.V_GEOGRAPHY_SCORES "
            "WHERE SCORE_AFFORDABILITY_NEED_SCORE IS NOT NULL AND SCORE_AFFORDABILITY_NEED_SCORE <> ''"
        ).fetchone()[0]
        print(json.dumps({
            "status": "ok",
            "database": database,
            "tract_rows": count,
            "affordability_rows": affordability,
            "source_rows": len(registry),
            "replace_demo": replace_demo,
        }))
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - CLI should report a concise operational failure
        print(f"Snowflake demo load failed: {exc.__class__.__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
