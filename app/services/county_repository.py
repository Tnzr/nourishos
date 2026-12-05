"""Local public-source fixture provider; no implicit live-to-demo fallback."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv

from app.services.county_scoring import score_rows

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/county_demo"


def read_json(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_demo():
    load_dotenv(ROOT / ".env", override=False)
    if os.getenv("DEMO_MODE", "true").lower() not in {"true", "1", "yes"}:
        raise RuntimeError("This P0 county app supports DEMO_MODE=true only. Live Snowflake is not verified; no silent fallback was performed.")
    rows = score_rows(read_json("florida_counties.json"))
    return {"rows": rows, "geometry": read_json("florida_counties.geojson"), "metadata": read_json("indicator_metadata.json"), "sources": read_json("sources.json"), "manifest": read_json("manifest.json")}
