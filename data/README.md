# NourishOS demo data provenance

The files in this directory are a **limited public-source demo extract**, not a live Snowflake export and not a complete food-system assessment. They contain only values retrieved from the official public sources registered in `sources.json`; no numeric values are synthetic. Missing source values remain null and are displayed as `N/A`.

## Scope and use

- Geographic coverage: Florida counties, with Miami-Dade County (`12086`) as the default selection. State FIPS and county GEOIDs are stored as strings.
- Geometry: U.S. Census Bureau county cartographic boundaries, simplified for local map rendering.
- Score coverage: percentile scores are calculated within the counties present in the active extract. They describe relative position in this extract, not absolute need, causation, or policy eligibility.
- Methodology: `prototype.v0.1`, using `config/indicator_weights.yaml`.
- Runtime mode: `DEMO_MODE=true`; this is a frozen fixture, not a live Snowflake session.

`scripts/ingest_public_data.py` records retrieval metadata and source URLs alongside the extract. `docs/data-dictionary.md` maps each original field to its publisher, reference period, unit, and limitations. Any failed source download is reported and left missing rather than replaced with an invented value.
