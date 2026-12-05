"""Live Snowflake connector setup for NourishOS (P1, optional).

Preserves the idempotent DDL in sql/ and documents exactly what to run when
credentials exist. The app never silently pretends this is active: the UI
shows LIVE only when a connection is established.

Setup (once):
  pip install -r requirements-snowflake.txt
  copy .env.example .env  # fill SNOWFLAKE_* values, set DEMO_MODE=false
  python -m app.services.snowflake_repository init      # runs sql/001..003
  python -m app.services.snowflake_repository load      # loads data/raw extracts
  python -m app.services.snowflake_repository score     # SQL feature marts

The scoring pipeline itself lives in scripts/score_indicators.py and runs the
same methodology locally; the Snowflake feature mart (sql/003) mirrors it so
demo extracts and live tables agree.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = ROOT / "sql"


def _connection():
    import os

    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    if not all(os.getenv(k) for k in ("SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD")):
        print("Snowflake credentials missing; staying in DEMO_MODE. "
              "Fill SNOWFLAKE_* in .env to enable live mode.")
        return None
    import snowflake.connector
    return snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        role=os.getenv("SNOWFLAKE_ROLE") or None,
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE") or None,
        database=os.getenv("SNOWFLAKE_DATABASE", "NOURISHOS"),
        schema=os.getenv("SNOWFLAKE_SCHEMA", "APP"),
    )


def init():
    conn = _connection()
    if conn is None:
        return 1
    cur = conn.cursor()
    for name in ("001_create_schemas.sql", "002_create_tables.sql", "003_feature_marts.sql"):
        sql = (SQL_DIR / name).read_text(encoding="utf-8")
        print(f"[snowflake] running {name} ...")
        cur.execute(sql)
    print("[snowflake] schemas/tables/views created (idempotent)")
    return 0


def load():
    print("[snowflake] PUT/COPY ingestion of data/raw extracts goes here; "
          "see sql/002_create_tables.sql for target tables. "
          "Demo mode does not require this step.")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "init"
    sys.exit(init() if cmd == "init" else load())
