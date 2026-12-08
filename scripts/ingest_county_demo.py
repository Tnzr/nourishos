"""Freeze official Florida county inputs for the standalone P0 demo."""
import csv
import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests
import shapefile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "county_demo"
USDA_URL = "https://www.ers.usda.gov/media/5570/food-environment-atlas-csv-files.zip?v=42791"
CDC_URL = "https://data.cdc.gov/resource/i46a-9kgh.json?stateabbr=FL&$limit=100"
GEO_URL = "https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_county_500k.zip"
USDA_FIELDS = {
    "low_income_low_access_rate": "PCT_LACCESS_LOWI19",
    "no_vehicle_low_access_rate": "PCT_LACCESS_HHNV19",
    "poverty_rate": "POVRATE21", "median_income": "MEDHHINC21",
    "snap_retailer_count": "SNAPS23", "snap_retailers_per_1k": "SNAPSPTH23",
    "grocery_stores_per_1k": "GROCPTH20", "farmers_market_count": "FMRKT18",
    "farmers_markets_per_1k": "FMRKTPTH18",
    "direct_sales_farm_count": "DIRSALES_FARMS17", "vegetable_farm_count": "VEG_FARMS17",
}
CDC_FIELDS = {"diabetes_rate": "diabetes_crudeprev", "obesity_rate": "obesity_crudeprev", "high_blood_pressure_rate": "bphigh_crudeprev"}


def fetch(url):
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    return response.content


def number(value):
    try:
        result = float(value)
        return result if result >= 0 else None
    except (TypeError, ValueError):
        return None


def save(name, value):
    path = DATA / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")


def main():
    retrieved = datetime.now(timezone.utc).isoformat()
    usda_bytes = fetch(USDA_URL)
    archive = zipfile.ZipFile(io.BytesIO(usda_bytes))
    variables = list(csv.DictReader(io.TextIOWrapper(archive.open("VariableList.csv"), encoding="utf-8-sig")))
    lookup = {row["Variable_Code"]: row for row in variables}
    if set(USDA_FIELDS.values()) - set(lookup):
        raise ValueError("Publisher variable codes changed")
    raw = [row for row in csv.DictReader(io.TextIOWrapper(archive.open("StateAndCountyData.csv"), encoding="utf-8-sig")) if row["State"] == "FL" and row["Variable_Code"] in USDA_FIELDS.values()]
    save("raw/usda_florida.json", raw)
    cdc_bytes = fetch(CDC_URL)
    cdc = json.loads(cdc_bytes)
    if len(cdc) != 67:
        raise ValueError(f"Expected 67 Florida counties, received {len(cdc)}")
    save("raw/cdc_florida.json", cdc)
    counties = {}
    for row in raw:
        geoid = row["FIPS"].zfill(5)
        item = counties.setdefault(geoid, {"geography_id": geoid, "geography_level": "county", "state_fips": "12", "county_fips": geoid, "name": row["County"]})
        key = next(key for key, code in USDA_FIELDS.items() if code == row["Variable_Code"])
        item[key] = number(row["Value"])
    for row in cdc:
        item = counties[row["countyfips"]]
        item["population"] = number(row["totalpopulation"])
        for key, code in CDC_FIELDS.items():
            item[key] = number(row.get(code))
    geometry_bytes = fetch(GEO_URL)
    archive = zipfile.ZipFile(io.BytesIO(geometry_bytes))
    parts = {suffix: io.BytesIO(archive.read(next(n for n in archive.namelist() if n.endswith(suffix)))) for suffix in (".shp", ".shx", ".dbf")}
    reader = shapefile.Reader(shp=parts[".shp"], shx=parts[".shx"], dbf=parts[".dbf"])
    features = []
    for record in reader.iterShapeRecords():
        prop = record.record.as_dict()
        if prop["STATEFP"] != "12":
            continue
        geoid = prop["GEOID"]
        county_health = next(row for row in cdc if row["countyfips"] == geoid)
        point = county_health.get("geolocation", {}).get("coordinates")
        if not point or len(point) != 2:
            raise ValueError(f"CDC map center missing for {geoid}")
        counties[geoid]["longitude"] = point[0]
        counties[geoid]["latitude"] = point[1]
        features.append({"type": "Feature", "id": geoid, "properties": {"geography_id": geoid, "name": prop["NAME"]}, "geometry": record.shape.__geo_interface__})
    save("florida_counties.geojson", {"type": "FeatureCollection", "features": features})
    save("florida_counties.json", sorted(counties.values(), key=lambda row: row["geography_id"]))
    metadata = {}
    for key, code in USDA_FIELDS.items():
        variable = lookup[code]
        metadata[key] = {"label": variable["Variable_Name"], "unit": variable["Units"], "year": variable["Variable_Name"].rsplit(", ", 1)[-1], "source_id": "usda_fea_2025", "source_field": code, "confidence": "medium", "is_estimate": True}
    for key, code in CDC_FIELDS.items():
        metadata[key] = {"label": key.replace("_", " ").capitalize() + " (adult crude prevalence)", "unit": "Percent", "year": "2023", "source_id": "cdc_places_county_2025", "source_field": code, "confidence": "medium", "is_estimate": True}
    metadata["population"] = {"label": "County population estimate", "unit": "Count", "year": "2023", "source_id": "cdc_places_county_2025", "source_field": "totalpopulation", "confidence": "medium", "is_estimate": True}
    save("indicator_metadata.json", metadata)
    sources = [
        {"source_id": "usda_fea_2025", "source_name": "USDA Food Environment Atlas, July 2025 release", "publisher": "USDA ERS", "url": "https://www.ers.usda.gov/data-products/food-environment-atlas/data-access-and-documentation-downloads", "download_url": USDA_URL, "data_vintage": "2017–2023; see individual fields", "sha256": hashlib.sha256(usda_bytes).hexdigest(), "notes": "Access is 2019; production is 2017. Not current retailer inventory."},
        {"source_id": "cdc_places_county_2025", "source_name": "CDC PLACES county GIS-friendly 2025 release", "publisher": "CDC", "url": "https://data.cdc.gov/d/i46a-9kgh", "download_url": CDC_URL, "data_vintage": "2023 estimates; 2025 release", "sha256": hashlib.sha256(cdc_bytes).hexdigest(), "notes": "Model-based adult crude prevalence; not observed diagnoses or causal effects."},
        {"source_id": "census_boundaries_2023", "source_name": "2023 Census county cartographic boundaries, 1:500,000", "publisher": "U.S. Census Bureau", "url": GEO_URL, "data_vintage": "2023", "sha256": hashlib.sha256(geometry_bytes).hexdigest(), "notes": "County boundaries and internal points; no tract-level inference."},
    ]
    for source in sources:
        source.update({"loaded_at": retrieved, "geography_level": "county", "license_terms": "Federal public aggregate data; cite publisher"})
    save("sources.json", sources)
    save("manifest.json", {"mode": "public_source_fixture", "retrieved_at": retrieved, "county_count": len(counties), "geometry_count": len(features), "not_snowflake_export": True, "missing_sources": ["Direct ACS API requires a key; USDA published socioeconomic estimates used instead.", "FEMA download returned HTTP 403; hazard scores remain missing.", "Resilience is a social/access proxy, NOT a FEMA hazard score."]})
    print(f"Saved {len(counties)} real Florida counties and {len(features)} boundaries to {DATA}")


if __name__ == "__main__":
    main()
