USE DATABASE NOURISHOS;

-- Application-facing read view. Scoring jobs write FEATURES.GEOGRAPHY_FOOD_SYSTEM;
-- this view intentionally exposes stable names to the app.

CREATE OR REPLACE VIEW APP.V_GEOGRAPHY_SCORES AS
SELECT
  geography_id,
  geography_level,
  name,
  population,
  median_income,
  poverty_rate,
  no_vehicle_rate,
  no_internet_rate,
  snap_retailer_count,
  snap_retailers_per_10k,
  low_income_low_access_rate,
  food_insecurity_rate,
  child_food_insecurity_rate,
  food_budget_shortfall_annual,
  avg_meal_cost,
  diabetes_rate,
  obesity_rate,
  high_blood_pressure_rate,
  hurricane_risk_score,
  flood_risk_score,
  heat_risk_score,
  social_vulnerability_score,
  community_resilience_score,
  food_access_gap_score,
  affordability_need_score,
  nutrition_health_burden_score,
  production_opportunity_score,
  distribution_capacity_score,
  resilience_risk_score,
  food_sovereignty_score,
  intervention_priority_score,
  data_completeness_score,
  score_methodology_version,
  score_generated_at
FROM FEATURES.GEOGRAPHY_FOOD_SYSTEM;

CREATE OR REPLACE VIEW APP.V_SOURCE_REGISTRY AS
SELECT * FROM META.SOURCE_REGISTRY;
