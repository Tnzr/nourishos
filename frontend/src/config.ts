/** The seven derived indicator layers served by /api/geojson. */
export interface LayerDef {
  column: string;
  label: string;
  short: string;
  /** true when a high value is the good direction (drives the color ramp) */
  goodHigh: boolean;
  blurb: string;
}

export const LAYERS: LayerDef[] = [
  {
    column: "score_food_access_gap_score",
    label: "Food Access Gap",
    short: "Access Gap",
    goodHigh: false,
    blurb: "Distance/vehicle burden to SNAP retailers + access flags (USDA SRAM). Higher = worse access.",
  },
  {
    column: "score_affordability_need_score",
    label: "Affordability Need",
    short: "Affordability",
    goodHigh: false,
    blurb: "Income, poverty and vehicle-access economic need. Higher = greater need.",
  },
  {
    column: "score_nutrition_health_burden_score",
    label: "Nutrition-Health Burden",
    short: "Health Burden",
    goodHigh: false,
    blurb: "CDC PLACES diet-related chronic-disease burden. Higher = greater burden. Associations, not proven causation.",
  },
  {
    column: "score_production_opportunity_score",
    label: "Production Opportunity",
    short: "Production",
    goodHigh: true,
    blurb: "Land/urban-rural opportunity signals for local production. Higher = stronger opportunity.",
  },
  {
    column: "score_resilience_risk_score",
    label: "Resilience Risk",
    short: "Resilience Risk",
    goodHigh: false,
    blurb: "FEMA NRI tract risk, social vulnerability and community resilience. Higher = greater risk.",
  },
  {
    column: "score_food_sovereignty_score",
    label: "Food Sovereignty Score",
    short: "Sovereignty",
    goodHigh: true,
    blurb: "Transparent prototype composite (weights in config/indicator_weights.yaml, methodology prototype.v0.1). Higher = stronger capacity.",
  },
  {
    column: "score_intervention_priority_score",
    label: "Intervention Priority",
    short: "Priority",
    goodHigh: false,
    blurb: "Where needs converge across layers. Higher = higher prototype priority for intervention.",
  },
];

export const AUDIENCES = [
  { id: "community_org", label: "Community organization" },
  { id: "city_county", label: "City / county planner" },
  { id: "resident", label: "Resident" },
  { id: "state_econ_dev", label: "State / economic development" },
] as const;

export type AudienceId = (typeof AUDIENCES)[number]["id"];
