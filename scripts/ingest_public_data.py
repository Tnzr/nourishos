"""NourishOS public-data ingestion for Miami-Dade County, FL (FIPS 12086).

Downloads real public aggregate data only. Every source is recorded in the
source registry; sources that cannot be reached are logged as gaps and left
null downstream (never imputed to zero).

Outputs:
  data/raw/                         per-source raw extracts (as downloaded)
  data/sample/florida_miami_dade_extract.csv   merged tract-level extract
  data/sample/source_registry.json  META.SOURCE_REGISTRY-shaped entries
  data/sample/tract_geometry.geojson  tract boundaries (TIGER cartographic)

Usage:
  python scripts/ingest_public_data.py --county 12086 --state 12
"""
import argparse
import csv
import io
import json
import os
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests
import shapefile  # pyshp

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SAMPLE = ROOT / "data" / "sample"

STATE_FIPS = "12"
COUNTY_FIPS = "12086"
COUNTY_NAME = "Miami-Dade"

# Verified source URLs (checked 2026-12-05)
TIGER_URL = "https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_12_tract_500k.zip"
SRAM_URL = "https://www.ers.usda.gov/media/29395/2025-snap-authorized-retailer-access-map-sram-data.zip?v=27411"
PLACES_URL = "https://data.cdc.gov/resource/yjkw-uj5s.json"
NRI_URLS = [
    "https://hazards.fema.gov/nri/Content/Static/Data/DataTables/NRI_Table_Counties/NRI_Table_Counties.csv",
    "https://hazards.fema.gov/nri/Content/Static/Data/DataTables/NRI_Table_CensusTracts/NRI_Table_CensusTracts.csv",
]
ACS_BASE = "https://api.census.gov/data/2023/acs/acs5"
# Key-free mirror (Census Reporter). The Census API has required a key since 2025
# and returns an HTML "Missing Key" page with HTTP 200 for keyless requests, so
# this mirror is the default path and ACS_BASE is only used when a key is set.
ACS_REPORTER = "https://api.censusreporter.org/1.0/data/show/latest"
ACS_REPORTER_TABLES = {
    "B01003": {"estimate": {"B01003001": "population"}},
    "B19013": {"estimate": {"B19013001": "median_income"}},
    "B17001": {"estimate": {"B17001001": "poverty_universe", "B17001002": "poverty_count"}},
    "B08201": {"estimate": {"B08201001": "households_total", "B08201002": "households_no_vehicle"}},
    "B28002": {"estimate": {"B28002001": "internet_universe", "B28002013": "internet_none"}},
}

# ACS 5-year (2023) variables used by scoring
ACS_VARS = {
    "B01003_001E": "population",
    "B19013_001E": "median_income",
    "B17001_001E": "poverty_universe",
    "B17001_002E": "poverty_count",
    "B08201_001E": "households_total",
    "B08201_002E": "households_no_vehicle",
    "B28002_001E": "internet_universe",
    "B28002_013E": "internet_none",
}

SOURCES = {
    "tiger_tracts_2023": {
        "source_name": "TIGER/Line Cartographic Boundary File, 2023 Census Tracts (FL)",
        "publisher": "U.S. Census Bureau",
        "url": TIGER_URL,
        "data_vintage": "2023",
        "geography_level": "tract",
        "license_terms": "public domain",
        "notes": "Geometry only; no attributes.",
    },
    "census_acs_2023": {
        "source_name": "American Community Survey 5-Year Estimates (2023)",
        "publisher": "U.S. Census Bureau",
        "url": "https://www.census.gov/programs-surveys/acs/data/data-via-api.html",
        "data_vintage": "2019-2023",
        "geography_level": "tract",
        "license_terms": "public domain",
        "notes": "Population, income, poverty, vehicle access, internet access.",
    },
    "cdc_places_2025": {
        "source_name": "PLACES: Census Tract Data (GIS Friendly Format), 2025 release",
        "publisher": "CDC",
        "url": "https://data.cdc.gov/500-Cities-Places/PLACES-Census-Tract-Data-GIS-Friendly-Format-2025-/yjkw-uj5s",
        "data_vintage": "2025 release (model-based estimates)",
        "geography_level": "tract",
        "license_terms": "public domain (CDC Socrata open data)",
        "notes": "Model-based small-area estimates; is_estimate=true. Includes food insecurity and SNAP-participation social-need measures.",
    },
    "usda_sram_2025": {
        "source_name": "SNAP-authorized Retailer Access Map (SRAM) 2025",
        "publisher": "USDA Economic Research Service",
        "url": "https://ers.usda.gov/data-products/food-access-research-atlas/download-the-data",
        "data_vintage": "2025 SRAM release",
        "geography_level": "tract",
        "license_terms": "public domain (USDA ERS)",
        "notes": "Tract-level food-access measures based on 2020 tract polygons.",
    },
    "fema_nri_tracts": {
        "source_name": "FEMA National Risk Index, Census Tracts (ArcGIS feature service)",
        "publisher": "FEMA",
        "url": "https://www.arcgis.com/home/item.html?id=9da4eeb936544335a6db0cd7a8448a51",
        "data_vintage": "NRI 2024 release",
        "geography_level": "tract",
        "license_terms": "public domain (FEMA)",
        "notes": "Tract-level risk/social-vulnerability/community-resilience/expected-annual-loss scores.",
    },
}


def log(msg):
    print(f"[ingest] {msg}", flush=True)


def fetch(url, **kw):
    r = requests.get(url, timeout=180, headers={"User-Agent": "NourishOS-hackathon/0.1"}, **kw)
    r.raise_for_status()
    return r


def _ring_area(ring):
    return sum((ring[i][0] * ring[(i + 1) % len(ring)][1] -
                ring[(i + 1) % len(ring)][0] * ring[i][1])
               for i in range(len(ring))) / 2.0


def _point_in_ring(point, ring):
    x, y = point
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def group_polygon_rings(rings):
    """Return GeoJSON polygons: exterior rings plus correctly nested holes.

    TIGER shapefile parts may include disjoint exterior rings. Treating all
    parts as rings of one Polygon makes disjoint land areas look like holes.
    Shapefile polygon orientation identifies exteriors and holes; holes are
    assigned to the exterior ring containing their first point.
    """
    exteriors, holes = [], []
    for ring in rings:
        # In lon/lat coordinates TIGER exterior rings are clockwise (negative signed area).
        (exteriors if _ring_area(ring) < 0 else holes).append(ring)
    if not exteriors and rings:
        exteriors, holes = rings[:1], rings[1:]
    polygons = [[ring] for ring in exteriors]
    for hole in holes:
        target = 0
        point = hole[0]
        for idx, polygon in enumerate(polygons):
            if _point_in_ring(point, polygon[0]):
                target = idx
                break
        if polygons:
            polygons[target].append(hole)
    return polygons


def download_tiger_geoms(state_fips):
    """Download TIGER cartographic tracts, return {geoid: geometry (list of rings)}."""
    log(f"downloading TIGER tracts for state {state_fips} ...")
    zbytes = fetch(TIGER_URL).content
    (RAW / "tiger").mkdir(parents=True, exist_ok=True)
    (RAW / "tiger" / "tracts.zip").write_bytes(zbytes)
    zf = zipfile.ZipFile(io.BytesIO(zbytes))
    shp_path = next(n for n in zf.namelist() if n.endswith(".shp"))
    zf.extract(shp_path, RAW / "tiger")
    zf.extract(shp_path.replace(".shp", ".dbf"), RAW / "tiger")
    zf.extract(shp_path.replace(".shp", ".shx"), RAW / "tiger")
    base = str(RAW / "tiger" / shp_path[:-4])
    sf = shapefile.Reader(base)
    geoms = {}
    for sr in sf.shapeRecords():
        rec = sr.record.as_dict()
        geoid = f"{rec['STATEFP']}{rec['COUNTYFP']}{rec['TRACTCE']}"
        if rec["COUNTYFP"] != COUNTY_FIPS[2:]:
            continue
        rings = []
        shape = sr.shape
        pts = shape.points
        for i, start in enumerate(shape.parts):
            end = shape.parts[i + 1] if i + 1 < len(shape.parts) else len(pts)
            ring = [[round(x, 6), round(y, 6)] for x, y in pts[start:end]]
            if len(ring) >= 4:
                rings.append(ring)
        polygons = group_polygon_rings(rings)
        geoms[geoid] = {"type": "Polygon" if len(polygons) == 1 else "MultiPolygon",
                        "coordinates": polygons[0] if len(polygons) == 1 else polygons}
    log(f"TIGER: {len(geoms)} tracts in county {COUNTY_FIPS}")
    return geoms


def fetch_acs_tracts():
    census_key = os.environ.get("CENSUS_API_KEY")
    if census_key:
        return _fetch_acs_census_api(census_key)
    return _fetch_acs_census_reporter()


def _fetch_acs_census_reporter():
    """Key-free ACS 5-year pull via Census Reporter, for tracts in our county."""
    geo = f"140|05000US{STATE_FIPS}{COUNTY_FIPS[2:]}"
    url = (f"{ACS_REPORTER}?table_ids={','.join(ACS_REPORTER_TABLES)}"
           f"&geo_ids={geo}")
    log("downloading ACS 5-year tract data (Census Reporter mirror) ...")
    from urllib.parse import quote

    req = urllib.request.Request(
        url.replace("|", quote("|")),
        headers={"User-Agent": "NourishOS-ingest/1.0 (+https://github.com/Tnzr/nourishos)"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        payload = json.load(resp)
    log(f"ACS release: {payload.get('release', {}).get('name', 'unknown')}")
    out = {}
    for geoid_full, tables in payload.get("data", {}).items():
        geoid = geoid_full.replace("14000US", "")
        rec = {}
        for table, spec in ACS_REPORTER_TABLES.items():
            estimates = (tables.get(table) or {}).get("estimate") or {}
            for col_id, field in spec["estimate"].items():
                v = estimates.get(col_id)
                if v is None or (isinstance(v, (int, float)) and v < 0):
                    continue  # negative = Census "not available" sentinel
                rec[field] = float(v)
        _derive_acs_rates(rec)
        out[geoid] = rec
    log(f"ACS: {len(out)} tracts")
    return out


def _derive_acs_rates(rec):
    if rec.get("poverty_universe") and rec.get("poverty_count") is not None:
        rec["poverty_rate"] = round(100.0 * rec["poverty_count"] / rec["poverty_universe"], 2)
    if rec.get("households_total") and rec.get("households_no_vehicle") is not None:
        rec["no_vehicle_rate"] = round(100.0 * rec["households_no_vehicle"] / rec["households_total"], 2)
    if rec.get("internet_universe") and rec.get("internet_none") is not None:
        rec["no_internet_rate"] = round(100.0 * rec["internet_none"] / rec["internet_universe"], 2)


def _fetch_acs_census_api(census_key):
    get = "NAME," + ",".join(ACS_VARS)
    url = (f"{ACS_BASE}?get={get}&for=tract:*&in=state:{STATE_FIPS}+county:{COUNTY_FIPS[2:]}")
    url += f"&key={census_key}"
    log("downloading ACS 2023 5-year tract data ...")
    try:
        rows = fetch(url).json()
    except Exception as e:  # noqa: BLE001 - Census API requires a key since 2025
        log(f"ACS unavailable ({e.__class__.__name__}); socioeconomic fields "
            "will be documented as a gap.")
        return {}
    header, data = rows[0], rows[1:]
    out = {}
    for row in data:
        d = dict(zip(header, row))
        geoid = f"{d['state']}{d['county']}{d['tract']}"
        rec = {}
        for var, col in ACS_VARS.items():
            v = d[var]
            rec[col] = None if v in (-666666666, -666666668, "-666666666", "-666666668", "") else float(v)
        _derive_acs_rates(rec)
        rec["name"] = d["NAME"]
        out[geoid] = rec
    log(f"ACS: {len(out)} tracts")
    return out


def fetch_places_tracts():
    log("downloading CDC PLACES 2025 tract measures ...")
    params = {
        "$where": f"countyfips='{COUNTY_FIPS}'",
        "$limit": "10000",
    }
    rows = fetch(PLACES_URL, params=params).json()
    out = {}
    for d in rows:
        geoid = d["tractfips"]
        out[geoid] = {
            "total_population_18plus": float(d.get("totalpop18plus") or 0) or None,
            "population": _f(d.get("totalpopulation")),
            "diabetes_rate": _f(d.get("diabetes_crudeprev")),
            "obesity_rate": _f(d.get("obesity_crudeprev")),
            "high_blood_pressure_rate": _f(d.get("bphigh_crudeprev")),
            "poor_physical_health_rate": _f(d.get("phlth_crudeprev")),
            "disability_rate": _f(d.get("disability_crudeprev")),
            "food_insecurity_social_need_rate": _f(d.get("foodinsecu_crudeprev")),
            "snap_participation_rate": _f(d.get("foodstamp_crudeprev")),
        }
    log(f"PLACES: {len(out)} tracts")
    return out


def _f(v):
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def fetch_sram_tracts():
    log("downloading USDA SRAM 2025 tract data (18 MB zip) ...")
    zbytes = fetch(SRAM_URL).content
    (RAW / "sram").mkdir(parents=True, exist_ok=True)
    (RAW / "sram" / "sram_2025.zip").write_bytes(zbytes)
    zf = zipfile.ZipFile(io.BytesIO(zbytes))
    csv_name = next((n for n in zf.namelist() if n.lower().endswith(".csv")), None)
    if not csv_name:
        log("SRAM: no CSV inside zip; skipping")
        return {}
    with zf.open(csv_name) as fh:
        reader = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8-sig", errors="replace"))
        cols = {name.lower(): name for name in (reader.fieldnames or [])}

        def col(*candidates):
            for c in candidates:
                if c.lower() in cols:
                    return cols[c.lower()]
            # prefix match fallback (SRAM 2025 uses CensusTract20, DD_SRAM_* names)
            for c in candidates:
                matches = [k for k in cols if k.startswith(c.lower())]
                if matches:
                    return cols[matches[0]]
            return None

        tract_col = col("censustract", "tract", "geoid")
        liaccess_col = col("lilatracts_1and10", "lila_tract_1and10", "dd_sram_lilatracts_1and10")
        lapop_col = col("dd_sram_lapop1_10", "dd_sram_lapop05_10", "dd_sram_lapop1_20")
        lila1_col = col("dd_sram_lalowi1share", "dd_sram_lalowi10share")
        if not tract_col:
            log(f"SRAM: no tract column in {reader.fieldnames[:15]}")
            return {}
        out = {}
        for row in reader:
            tract = str(row.get(tract_col, "")).strip()
            if not (tract.startswith(COUNTY_FIPS) and len(tract) == 11):
                continue

            def num(c):
                return _f(row[c]) if c else None

            low_access_share = num(lila1_col)
            if low_access_share is not None and not 0.0 <= low_access_share <= 100.0:
                low_access_share = None
            out[tract] = {
                "low_income_low_access_flag": num(liaccess_col),
                "low_access_population": num(lapop_col),
                "low_income_low_access_share": low_access_share,
            }
    log(f"SRAM: {len(out)} tracts (columns parsed from {csv_name})")
    if not out:
        log(f"SRAM: available columns were {reader.fieldnames[:20]}")
    return out


def fetch_nri_county():
    for url in NRI_URLS:
        try:
            log(f"trying FEMA NRI county CSV: {url}")
            text = fetch(url).text
            (RAW / "nri").mkdir(parents=True, exist_ok=True)
            (RAW / "nri" / "nri_counties.csv").write_text(text)
            reader = csv.DictReader(io.StringIO(text))
            for row in reader:
                if str(row.get("STCOFIPS", row.get("COUNTYFIPS", ""))).strip() == COUNTY_FIPS:
                    return {
                        "hurricane_risk_score": _f(row.get("HR_RISKS") or row.get("HRCN_RISKS")),
                        "flood_risk_score": _f(row.get("CFLD_RISKS") or row.get("RFLD_RISKS")),
                        "heat_risk_score": _f(row.get("HWAV_RISKS")),
                        "social_vulnerability_score": _f(row.get("SOVI_SCORE") or row.get("SOVI_VALUE")),
                        "community_resilience_score": _f(row.get("CR_SCORE") or row.get("RESL_VALUE")),
                    }
            log("NRI: county row not found in table")
            return {}
        except Exception as e:  # noqa: BLE001 - record which URL failed
            log(f"NRI source failed: {e}")
    log("NRI: all URLs failed; hazard measures will be documented as a gap")
    return {}


NRI_TRACTS_URL = ("https://services.arcgis.com/XG15cJAlne2vxtgt/arcgis/rest/services/"
                  "National_Risk_Index_Census_Tracts/FeatureServer/0/query")


def fetch_nri_tracts():
    """FEMA National Risk Index, tract level, via FEMA's ArcGIS feature service
    (National_Risk_Index_Census_Tracts; NRI 2024 release)."""
    fields = "TRACTFIPS,POPULATION,RISK_SCORE,RISK_RATNG,SOVI_SCORE,RESL_SCORE,EAL_SCORE"
    out, offset = {}, 0
    while True:
        url = (f"{NRI_TRACTS_URL}?where=TRACTFIPS+like+'{COUNTY_FIPS}%25'"
               f"&outFields={fields}&returnGeometry=false&f=json"
               f"&resultRecordCount=1000&resultOffset={offset}")
        data = fetch(url).json()
        feats = data.get("features", [])
        if not feats:
            break
        for f in feats:
            a = f["attributes"]
            tract = str(a.get("TRACTFIPS", "")).strip()
            if tract:
                out[tract] = {
                    "nri_risk_score": _f(a.get("RISK_SCORE")),
                    "nri_risk_rating": a.get("RISK_RATNG") or None,
                    "nri_social_vulnerability_score": _f(a.get("SOVI_SCORE")),
                    "nri_community_resilience_score": _f(a.get("RESL_SCORE")),
                    "nri_expected_annual_loss_score": _f(a.get("EAL_SCORE")),
                }
        offset += len(feats)
        if offset >= (data.get("count") or offset) or len(feats) < 1000:
            break
    log(f"NRI: {len(out)} tracts via ArcGIS feature service")
    return out


def main():
    global COUNTY_FIPS, COUNTY_NAME
    ap = argparse.ArgumentParser()
    ap.add_argument("--geography", default="florida")
    ap.add_argument("--state", default=STATE_FIPS)
    ap.add_argument("--county", default=COUNTY_FIPS)
    args = ap.parse_args()
    COUNTY_FIPS = args.county
    if args.county != "12086":
        COUNTY_NAME = args.county  # name lookup left as Miami-Dade default for MVP

    RAW.mkdir(parents=True, exist_ok=True)
    SAMPLE.mkdir(parents=True, exist_ok=True)
    gaps = []

    geoms = download_tiger_geoms(args.state)
    acs = fetch_acs_tracts()
    if not acs:
        gaps.append("census_acs_2023: Census API requires a key; set CENSUS_API_KEY and rerun to add "
                    "median income, poverty and vehicle-access fields")
    places = fetch_places_tracts()
    sram = fetch_sram_tracts()
    nri = fetch_nri_tracts()
    if not nri:
        nri = fetch_nri_county()
        gaps.append("fema_nri: tract service unavailable; hazard measures left null")

    tracts = sorted(set(acs) | set(places) | set(sram) | set(geoms))
    log(f"merged tract universe: {len(tracts)}")

    merged_rows = []
    for geoid in tracts:
        row = {"geography_id": geoid,
               "state_fips": args.state,
               "county_fips": COUNTY_FIPS,
               "geography_level": "tract",
               "name": (acs.get(geoid) or {}).get("name", ""),
               "has_geometry": "yes" if geoid in geoms else "no"}
        for src in (acs, places, sram, nri):
            for k, v in src.get(geoid, {}).items():
                if k != "name":
                    row[k] = v
        merged_rows.append(row)

    fieldnames = []
    for r in merged_rows:
        for k in r:
            if k not in fieldnames:
                fieldnames.append(k)

    out_csv = SAMPLE / "florida_miami_dade_extract.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(merged_rows)
    log(f"wrote {out_csv} ({len(merged_rows)} rows)")

    geojson = {"type": "FeatureCollection", "features": [
        {"type": "Feature",
         "properties": {"geography_id": g},
         "geometry": geoms[g]} for g in geoms]}
    out_geo = SAMPLE / "tract_geometry.geojson"
    out_geo.write_text(json.dumps(geojson))
    log(f"wrote {out_geo}")

    registry = []
    for sid, meta in SOURCES.items():
        registry.append({"source_id": sid, **meta, "loaded_at": datetime.now(timezone.utc).isoformat()})
    if gaps:
        registry.append({"source_id": "ingest_gaps", "notes": "; ".join(gaps),
                         "loaded_at": datetime.now(timezone.utc).isoformat()})
    out_reg = SAMPLE / "source_registry.json"
    out_reg.write_text(json.dumps(registry, indent=2))
    log(f"wrote {out_reg} with {len(registry)} entries")

    # Geometry/attribute coverage report (truthful, not imputed)
    for label, d in (("acs", acs), ("places", places), ("sram", sram), ("nri", nri)):
        overlap = len(set(d) & set(geoms))
        log(f"coverage {label}: {overlap}/{len(geoms)} tracts with geometry")
    if gaps:
        print("GAPS:", *gaps, sep="\n  - ")


if __name__ == "__main__":
    sys.exit(main())
