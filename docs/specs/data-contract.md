# NourishOS Data Contract

## Geographic keys

- `state_fips`: two-character string, Florida is `12`.
- `county_fips`: five-character string, Miami-Dade is `12086`.
- `tract_geoid`: eleven-character census tract GEOID.
- `county_geoid`: five-character county GEOID.
- Never store GEOIDs as integers because leading zeroes matter nationally.

## Required source registry

Table: `META.SOURCE_REGISTRY`

| column | type | purpose |
|---|---|---|
| source_id | string | stable key such as `usda_sram_2025` |
| source_name | string | human-readable name |
| publisher | string | publishing organization |
| url | string | canonical source URL |
| data_vintage | string | release/reference period |
| geography_level | string | tract/county/state/point |
| license_terms | string | public domain or restrictions if known |
| loaded_at | timestamp | ingestion time |
| notes | string | caveats |

## Core geography table

Table: `STAGED.GEOGRAPHY`

| column | type | purpose |
|---|---|---|
| geography_id | string | canonical GEOID |
| geography_level | string | `tract` or `county` |
| state_fips | string | state FIPS |
| county_fips | string | county FIPS |
| name | string | display label |
| population | number | total population where available |
| geometry_geojson | string/object | boundary geometry if not native geography |
| source_id | string | source registry key |

## Raw source tables

Minimum examples:

- `RAW.ACS_TRACT`
- `RAW.USDA_SRAM_TRACT`
- `RAW.USDA_SNAP_RETAILER`
- `RAW.CDC_PLACES_TRACT`
- `RAW.FEMA_NRI_TRACT`
- `RAW.USDA_FOOD_ENVIRONMENT_COUNTY`
- `RAW.FEEDING_AMERICA_COUNTY`

Raw tables must preserve source column names or provide a mapping table. Do not overwrite raw values.

## Staged canonical indicator table

Table: `STAGED.INDICATOR_OBSERVATION`

| column | type | purpose |
|---|---|---|
| geography_id | string | tract/county GEOID |
| geography_level | string | tract/county |
| indicator_id | string | canonical indicator key |
| value_raw | number/string | original value |
| unit | string | percent, dollars, count, minutes, miles, index |
| year | string | reference year or range |
| source_id | string | source registry key |
| confidence | string | high/medium/low |
| is_estimate | boolean | whether modeled/estimated |
| loaded_at | timestamp | ingestion time |

## Feature mart table

Table: `FEATURES.GEOGRAPHY_FOOD_SYSTEM`

One row per geography. Suggested columns:

### Identity/context

- `geography_id`
- `geography_level`
- `name`
- `population`
- `median_income`
- `poverty_rate`
- `no_vehicle_rate`
- `no_internet_rate`
- `disability_rate`

### Access/retail

- `snap_retailer_count`
- `snap_retailers_per_10k`
- `large_retailer_access_rate`
- `low_income_low_access_rate`
- `avg_distance_to_food_retail` if available
- `farmers_market_count` if available

### Food insecurity/cost

- `food_insecurity_rate`
- `child_food_insecurity_rate`
- `food_budget_shortfall_annual`
- `avg_meal_cost`
- `snap_participation_rate` if available

### Health

- `diabetes_rate`
- `obesity_rate`
- `high_blood_pressure_rate`
- `poor_physical_health_rate`

### Production/infrastructure

- `agricultural_sales` if available
- `farm_count` if available
- `local_food_infrastructure_count`
- `vacant_land_score` if locally sourced
- `production_opportunity_inputs_json`

### Resilience

- `hurricane_risk_score`
- `flood_risk_score`
- `heat_risk_score`
- `social_vulnerability_score`
- `community_resilience_score`

### Derived outputs

- `food_access_gap_score`
- `affordability_need_score`
- `nutrition_health_burden_score`
- `production_opportunity_score`
- `distribution_capacity_score`
- `resilience_risk_score`
- `food_sovereignty_score`
- `intervention_priority_score`
- `score_methodology_version`
- `score_generated_at`
- `data_completeness_score`

## Evidence pack JSON schema

The application and Gemma planner share this structure:

```json
{
  "schema_version": "nourishos.evidence.v1",
  "geography": {
    "id": "12086000000",
    "level": "tract",
    "name": "Example geography",
    "state": "FL",
    "county": "Miami-Dade"
  },
  "methodology": {
    "version": "prototype.v0.1",
    "normalized_scale": "0-100 percentile",
    "disclaimer": "Prototype composite methodology; not yet validated for policy use."
  },
  "indicators": [
    {
      "id": "poverty_rate",
      "label": "Poverty rate",
      "raw_value": 0,
      "unit": "percent",
      "year": "unknown",
      "normalized_value": 0,
      "direction": "higher_need",
      "source_id": "census_acs",
      "confidence": "medium"
    }
  ],
  "derived_scores": {
    "food_access_gap": {"value": 0, "interpretation": "higher means worse access"},
    "nutrition_health_burden": {"value": 0, "interpretation": "higher means greater burden"},
    "production_opportunity": {"value": 0, "interpretation": "higher means stronger opportunity"},
    "resilience_risk": {"value": 0, "interpretation": "higher means greater risk"},
    "food_sovereignty": {"value": 0, "interpretation": "higher means stronger capacity"}
  },
  "sources": [],
  "missing_data": [],
  "generated_at": "ISO-8601"
}
```

## Data quality rules

- Show `N/A` when data is missing; do not silently impute to zero.
- `data_completeness_score` is the share of expected indicators present.
- Every score must link to methodology version.
- Data vintages can differ; expose them in UI and evidence pack.
- If county-level data is joined to tracts, label it as county-context rather than tract-specific measurement.

## Source priority for MVP

1. Census ACS API or extract.
2. Census TIGER/tract geometry.
3. USDA SRAM/FARA machine-readable data.
4. USDA SNAP retailer current/historical CSV/API.
5. CDC PLACES GIS-friendly CSV/API.
6. FEMA National Risk Index download.
7. USDA Food Environment Atlas CSV.
8. Feeding America county data if accessible under terms.
