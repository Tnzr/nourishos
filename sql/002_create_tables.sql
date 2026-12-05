USE DATABASE NOURISHOS;

CREATE TABLE IF NOT EXISTS META.SOURCE_REGISTRY (
  source_id STRING NOT NULL PRIMARY KEY,
  source_name STRING NOT NULL,
  publisher STRING,
  url STRING,
  data_vintage STRING,
  geography_level STRING,
  license_terms STRING,
  loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
  notes STRING
);

CREATE TABLE IF NOT EXISTS META.METHODOLOGY_VERSION (
  methodology_version STRING NOT NULL PRIMARY KEY,
  description STRING,
  weights VARIANT,
  created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
  status STRING DEFAULT 'prototype'
);

CREATE TABLE IF NOT EXISTS STAGED.GEOGRAPHY (
  geography_id STRING NOT NULL,
  geography_level STRING NOT NULL,
  state_fips STRING,
  county_fips STRING,
  name STRING,
  population NUMBER,
  geometry_geojson STRING,
  source_id STRING,
  PRIMARY KEY (geography_level, geography_id)
);

CREATE TABLE IF NOT EXISTS STAGED.INDICATOR_OBSERVATION (
  geography_id STRING NOT NULL,
  geography_level STRING NOT NULL,
  indicator_id STRING NOT NULL,
  value_raw VARIANT,
  unit STRING,
  year STRING,
  source_id STRING,
  confidence STRING,
  is_estimate BOOLEAN DEFAULT FALSE,
  loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS RAW.USDA_SNAP_RETAILER (
  record_id NUMBER,
  store_name STRING,
  store_street_address STRING,
  additional_address STRING,
  city STRING,
  state STRING,
  zip5 STRING,
  zip4 STRING,
  county STRING,
  store_type STRING,
  latitude FLOAT,
  longitude FLOAT,
  incentive_program STRING,
  source_file STRING,
  loaded_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS FEATURES.GEOGRAPHY_FOOD_SYSTEM (
  geography_id STRING NOT NULL PRIMARY KEY,
  geography_level STRING NOT NULL,
  name STRING,
  population NUMBER,
  median_income NUMBER,
  poverty_rate FLOAT,
  no_vehicle_rate FLOAT,
  no_internet_rate FLOAT,
  disability_rate FLOAT,
  snap_retailer_count NUMBER,
  snap_retailers_per_10k FLOAT,
  large_retailer_access_rate FLOAT,
  low_income_low_access_rate FLOAT,
  farmers_market_count NUMBER,
  food_insecurity_rate FLOAT,
  child_food_insecurity_rate FLOAT,
  food_budget_shortfall_annual NUMBER,
  avg_meal_cost FLOAT,
  diabetes_rate FLOAT,
  obesity_rate FLOAT,
  high_blood_pressure_rate FLOAT,
  poor_physical_health_rate FLOAT,
  agricultural_sales NUMBER,
  farm_count NUMBER,
  local_food_infrastructure_count NUMBER,
  hurricane_risk_score FLOAT,
  flood_risk_score FLOAT,
  heat_risk_score FLOAT,
  social_vulnerability_score FLOAT,
  community_resilience_score FLOAT,
  food_access_gap_score FLOAT,
  affordability_need_score FLOAT,
  nutrition_health_burden_score FLOAT,
  production_opportunity_score FLOAT,
  distribution_capacity_score FLOAT,
  resilience_risk_score FLOAT,
  food_sovereignty_score FLOAT,
  intervention_priority_score FLOAT,
  data_completeness_score FLOAT,
  score_methodology_version STRING,
  score_generated_at TIMESTAMP_NTZ
);

CREATE TABLE IF NOT EXISTS META.LOAD_AUDIT (
  load_id STRING DEFAULT UUID_STRING(),
  source_id STRING,
  target_table STRING,
  rows_inserted NUMBER,
  rows_rejected NUMBER,
  started_at TIMESTAMP_NTZ,
  finished_at TIMESTAMP_NTZ,
  status STRING,
  notes STRING
);
