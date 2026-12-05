"""Data access layer for NourishOS.

Two providers behind one interface:
  - DemoProvider (DEMO_MODE=true or when Snowflake is not configured): reads
    the frozen extract exported from the scoring pipeline. This is NOT a live
    Snowflake session and the UI must label it as such.
  - SnowflakeProvider: real connection using the same contract, only when
    credentials are present in .env.
"""
import csv
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
SAMPLE = DATA / "sample"
PROCESSED = DATA / "processed"

METHODOLOGY_VERSION = "prototype.v0.1"


class DemoProvider:
    """Reads data/processed/tract_scores.csv + data/sample tract geometry."""

    def __init__(self):
        self.mode = "demo"
        self.mode_label = "DEMO — bundled public-data extract (not a live Snowflake session)"
        self._scores = None
        self._geometry = None

    def load(self):
        if self._scores is None:
            path = PROCESSED / "tract_scores.csv"
            if not path.exists():
                raise FileNotFoundError(
                    "No scored extract found. Run: python scripts/ingest_public_data.py "
                    "&& python scripts/score_indicators.py")
            with open(path, encoding="utf-8") as fh:
                self._scores = [dict(r) for r in csv.DictReader(fh)]
            for r in self._scores:
                r["geography_id"] = str(r["geography_id"])
        if self._geometry is None:
            gpath = SAMPLE / "tract_geometry.geojson"
            self._geometry = json.loads(gpath.read_text(encoding="utf-8")) if gpath.exists() else {"type": "FeatureCollection", "features": []}
        return self

    @property
    def scores(self):
        return self._scores or []

    def list_geographies(self):
        return [{"geography_id": r["geography_id"], "name": r.get("name", ""),
                 "population": _f(r.get("population")),
                 "intervention_priority_score": _f(r.get("score_intervention_priority_score"))}
                for r in self.scores]

    def get_geography(self, geoid):
        for r in self.scores:
            if r["geography_id"] == str(geoid):
                return r
        return None

    def geometry_for(self, geoids=None):
        feats = self._geometry.get("features", [])
        if geoids is None:
            return self._geometry
        keep = {str(g) for g in geoids}
        return {"type": "FeatureCollection",
                "features": [f for f in feats if f["properties"].get("geography_id") in keep]}

    def scored_geometry(self):
        """GeoJSON features joined with the scored attributes for pydeck."""
        scores = {r["geography_id"]: r for r in self.scores}
        out = []
        for f in self._geometry.get("features", []):
            gid = f["properties"].get("geography_id")
            if gid in scores:
                props = dict(f["properties"])
                props["scores"] = _numeric(scores[gid])
                out.append({"type": "Feature", "properties": props, "geometry": f["geometry"]})
        return {"type": "FeatureCollection", "features": out}

    def source_registry(self):
        path = SAMPLE / "source_registry.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


class SnowflakeProvider:
    """Live provider. Requires requirements-snowflake.txt and credentials."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.mode = "live_snowflake"
        self.mode_label = "LIVE — Snowflake (NOURISHOS.APP)"
        self._conn = None

    def _connect(self):
        if self._conn is None:
            import snowflake.connector
            self._conn = snowflake.connector.connect(
                account=self.cfg["SNOWFLAKE_ACCOUNT"],
                user=self.cfg["SNOWFLAKE_USER"],
                password=self.cfg["SNOWFLAKE_PASSWORD"],
                role=self.cfg.get("SNOWFLAKE_ROLE") or None,
                warehouse=self.cfg.get("SNOWFLAKE_WAREHOUSE") or None,
                database=self.cfg.get("SNOWFLAKE_DATABASE", "NOURISHOS"),
                schema=self.cfg.get("SNOWFLAKE_SCHEMA", "APP"),
            )
        return self._conn

    def _query(self, sql):
        cur = self._conn.cursor()
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]

    def load(self):
        self._connect()
        return self

    @property
    def scores(self):
        return self._query("SELECT * FROM APP.GEOGRAPHY_FOOD_SYSTEM")

    def list_geographies(self):
        return self._query(
            "SELECT geography_id, name, population, intervention_priority_score "
            "FROM APP.GEOGRAPHY_FOOD_SYSTEM")

    def get_geography(self, geoid):
        rows = self._query(
            "SELECT * FROM APP.GEOGRAPHY_FOOD_SYSTEM "
            f"WHERE geography_id = '{str(geoid)}'")
        return rows[0] if rows else None

    def source_registry(self):
        return self._query("SELECT * FROM META.SOURCE_REGISTRY")

    def scored_geometry(self):
        raise NotImplementedError("Geometry served from bundled GeoJSON in MVP; "
                                  "GEOGRAPHY type columns are in the Snowflake DDL.")


def _f(v):
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _numeric(row):
    return {k: _f(v) for k, v in row.items()
            if k not in ("geography_id", "name", "missing_components",
                         "score_methodology_version", "score_generated_at")}


def get_provider():
    """Factory honoring DEMO_MODE and credential availability."""
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    demo = os.getenv("DEMO_MODE", "true").strip().lower() == "true"
    sf_ok = all(os.getenv(k) for k in ("SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD"))
    if not demo and sf_ok:
        try:
            return SnowflakeProvider({k: os.getenv(k) for k in (
                "SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD",
                "SNOWFLAKE_ROLE", "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_DATABASE",
                "SNOWFLAKE_SCHEMA")}).load()
        except Exception as e:  # noqa: BLE001 - fall back, but say so
            p = DemoProvider().load()
            p.mode_label += f" (Snowflake connection failed: {e.__class__.__name__})"
            return p
    return DemoProvider().load()
