/** The seven derived indicator layers served by /api/geojson. */
export interface LayerDef {
  column: string;
  label: string;
  short: string;
  /** true when a high value is the good direction (drives the color ramp) */
  goodHigh: boolean;
  /** hierarchical grouping in the left panel */
  group: "Need & access" | "Opportunity & risk" | "Composite scores";
  blurb: string;
}

export const LAYER_GROUP_ORDER: LayerDef["group"][] = [
  "Need & access",
  "Opportunity & risk",
  "Composite scores",
];

export const LAYERS: LayerDef[] = [
  {
    column: "score_food_access_gap_score",
    label: "Food Access Gap",
    short: "Access Gap",
    goodHigh: false,
    group: "Need & access",
    blurb: "Distance/vehicle burden to SNAP retailers + access flags (USDA SRAM). Higher = worse access.",
  },
  {
    column: "score_affordability_need_score",
    label: "Affordability Need",
    short: "Affordability",
    goodHigh: false,
    group: "Need & access",
    blurb: "Poverty rate and median household income (Census ACS 2020–2024). Higher = greater economic need.",
  },
  {
    column: "score_nutrition_health_burden_score",
    label: "Nutrition-Health Burden",
    short: "Health Burden",
    goodHigh: false,
    group: "Need & access",
    blurb: "CDC PLACES diet-related chronic-disease burden. Higher = greater burden. Associations, not proven causation.",
  },
  {
    column: "score_production_opportunity_score",
    label: "Production Opportunity",
    short: "Production",
    goodHigh: true,
    group: "Opportunity & risk",
    blurb: "Local market size (population percentile) as a production-opportunity proxy. Land-use and infrastructure inputs are planned post-hackathon.",
  },
  {
    column: "score_resilience_risk_score",
    label: "Resilience Risk",
    short: "Resilience Risk",
    goodHigh: false,
    group: "Opportunity & risk",
    blurb: "FEMA NRI tract risk, social vulnerability and community resilience. Higher = greater risk.",
  },
  {
    column: "score_food_sovereignty_score",
    label: "Food Sovereignty Score",
    short: "Sovereignty",
    goodHigh: true,
    group: "Composite scores",
    blurb: "Transparent prototype composite (weights in config/indicator_weights.yaml, methodology prototype.v0.1). Higher = stronger capacity.",
  },
  {
    column: "score_intervention_priority_score",
    label: "Intervention Priority",
    short: "Priority",
    goodHigh: false,
    group: "Composite scores",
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
