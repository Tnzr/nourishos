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
        self._geometry = None

    def _connect(self):
        if self._conn is None:
            import snowflake.connector
            kwargs = {
                "account": self.cfg["SNOWFLAKE_ACCOUNT"],
                "user": self.cfg["SNOWFLAKE_USER"],
                "role": self.cfg.get("SNOWFLAKE_ROLE") or None,
                "warehouse": self.cfg.get("SNOWFLAKE_WAREHOUSE") or None,
                "database": self.cfg.get("SNOWFLAKE_DATABASE") or "NOURISHOS",
                "schema": self.cfg.get("SNOWFLAKE_SCHEMA") or "APP",
            }
            if self.cfg.get("SNOWFLAKE_PAT"):
                kwargs["token"] = self.cfg["SNOWFLAKE_PAT"]
                kwargs["authenticator"] = "programmatic_access_token"
            else:
                kwargs["password"] = self.cfg.get("SNOWFLAKE_PASSWORD")
            self._conn = snowflake.connector.connect(**kwargs)
        return self._conn

    def _query(self, sql, params=None):
        cur = self._conn.cursor()
        cur.execute(sql, params or ())
        cols = [d[0].lower() for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]

    def load(self):
        self._connect()
        gpath = SAMPLE / "tract_geometry.geojson"
        self._geometry = json.loads(gpath.read_text(encoding="utf-8")) if gpath.exists() else {"type": "FeatureCollection", "features": []}
        return self

    def _normalize_score_row(self, row):
        """Accept both the architecture DDL's unprefixed derived columns and the
        scoring pipeline's `score_*` export columns."""
        row = dict(row)
        for base in (
            "food_access_gap_score", "affordability_need_score",
            "nutrition_health_burden_score", "production_opportunity_score",
            "resilience_risk_score", "food_sovereignty_score",
            "intervention_priority_score",
        ):
            prefixed = f"score_{base}"
            if prefixed not in row and base in row:
                row[prefixed] = row[base]
        row["geography_id"] = str(row.get("geography_id", ""))
        return row

    @property
    def scores(self):
        return [self._normalize_score_row(r) for r in self._query("SELECT * FROM APP.V_GEOGRAPHY_SCORES")]

    def list_geographies(self):
        return [{"geography_id": r["geography_id"], "name": r.get("name", ""),
                 "population": _f(r.get("population")),
                 "intervention_priority_score": _f(r.get("score_intervention_priority_score"))}
                for r in self.scores]

    def get_geography(self, geoid):
        rows = self._query(
            "SELECT * FROM APP.V_GEOGRAPHY_SCORES WHERE geography_id = %s",
            (str(geoid),))
        return self._normalize_score_row(rows[0]) if rows else None

    def source_registry(self):
        return self._query("SELECT * FROM APP.V_SOURCE_REGISTRY")

    def scored_geometry(self):
        """Join live scores to the bundled Miami-Dade boundary extract.

        The MVP keeps geometry in versioned GeoJSON because the hackathon map only
        needs a frozen county boundary extract; Snowflake remains the source of
        scored attributes. GEOIDs are strings on both sides of the join.
        """
        scores = {str(r["geography_id"]): r for r in self.scores}
        out = []
        for f in self._geometry.get("features", []):
            gid = str(f["properties"].get("geography_id"))
            if gid in scores:
                props = dict(f["properties"])
                props["scores"] = _numeric(scores[gid])
                out.append({"type": "Feature", "properties": props, "geometry": f["geometry"]})
        return {"type": "FeatureCollection", "features": out}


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
    sf_ok = all(os.getenv(k) for k in ("SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER")) and bool(
        os.getenv("SNOWFLAKE_PASSWORD") or os.getenv("SNOWFLAKE_PAT"))
    if not demo and sf_ok:
        try:
            return SnowflakeProvider({k: os.getenv(k) for k in (
                "SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD", "SNOWFLAKE_PAT",
                "SNOWFLAKE_ROLE", "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_DATABASE",
                "SNOWFLAKE_SCHEMA")}).load()
        except Exception as e:  # noqa: BLE001 - fall back, but say so
            p = DemoProvider().load()
            p.mode_label += f" (Snowflake connection failed: {e.__class__.__name__})"
            return p
    return DemoProvider().load()
