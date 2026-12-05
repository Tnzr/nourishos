/** API payload types mirroring backend/main.py (nourishos.evidence.v1). */

export interface Health {
  status: string;
  mode: string;
  mode_label: string;
  methodology_version: string;
  tracts: number;
  layers: string[];
}

export interface SourceRegistryEntry {
  source_id: string;
  source_name?: string;
  publisher?: string;
  url?: string;
  data_vintage?: string;
  license_terms?: string;
  notes?: string;
}

export interface Summary {
  mode: string;
  mode_label: string;
  methodology_version: string;
  tract_count: number;
  mean_food_sovereignty_score: number | null;
  lila_tracts: number;
  top_priority_geographies: TopPriority[];
  sources: SourceRegistryEntry[];
}

export interface TopPriority {
  geography_id: string;
  intervention_priority_score: number | null;
  food_sovereignty_score: number | null;
}

export interface GeographyListItem {
  geography_id: string;
  name: string;
  population: number | null;
  intervention_priority_score: number | null;
}

export type TractFeature = GeoJSON.Feature<GeoJSON.Polygon | GeoJSON.MultiPolygon, TractProps>;

export interface TractProps {
  geography_id: string;
  [column: string]: unknown;
}

export interface TractCollection {
  type: "FeatureCollection";
  features: TractFeature[];
}

export interface Indicator {
  id: string;
  label: string;
  raw_value: number | string;
  unit: string;
  year: string;
  normalized_value: number | "N/A";
  direction: string;
  source_id: string;
  confidence: string;
}

export interface DerivedScore {
  value: number | "N/A";
  interpretation: string;
}

export interface MissingDatum {
  id: string;
  label: string;
  status: string;
}

export interface EvidencePack {
  schema_version: string;
  geography: { id: string; level: string; name: string; state: string; county: string };
  methodology: {
    version: string;
    weights: Record<string, number>;
    normalized_scale: string;
    disclaimer: string;
  };
  indicators: Indicator[];
  derived_scores: Record<string, DerivedScore>;
  sources: SourceRegistryEntry[];
  missing_data: MissingDatum[];
  caveats: string[];
  data_completeness_score: number;
  generated_at: string;
}

export interface PlanMeta {
  provider: string;
  model?: string;
  language: string;
  evidence_bound: boolean;
}

export interface PlanResponse {
  plan_markdown: string;
  meta: PlanMeta;
  geography_id: string;
  audience: string;
  language: string;
}

/** Ranked economic-development lead (prototype screening heuristic). */
export interface LeadDriver {
  label: string;
  value: number;
}

export interface Lead {
  geography_id: string;
  lead_score: number;
  need_index: number;
  opportunity_index: number;
  intervention_priority_score: number | null;
  population: number | null;
  low_income_low_access: boolean;
  median_income: number | null;
  poverty_rate: number | null;
  drivers: LeadDriver[];
  rationale: string;
}

export interface LeadsResponse {
  methodology_note: string;
  count: number;
  leads: Lead[];
}

/** Human-review-gated outreach packet generated for one tract. */
export interface OutreachScenario {
  id: string;
  label: string;
  capital_cost_low_usd: number;
  capital_cost_high_usd: number;
  capital_cost_midpoint_usd: number;
  capital_cost_label: string;
  time_to_launch: string;
  benefit_weight: number;
  benefit_cost_index: number;
  best_for: string;
  fit_reason?: string;
}

export interface OutreachTarget {
  id: string;
  name: string;
  type: string;
  role: string;
  fit_score: number;
  why_now: string;
  verification_required: boolean;
  seeded_demo_record: boolean;
}

export interface OutreachPacket {
  schema_version: string;
  generated_at: string;
  geography_id: string;
  region_label: string;
  deep_link: string;
  human_review_required: boolean;
  autonomy_boundary: string;
  investment_thesis: {
    headline: string;
    need_index: number | null;
    production_opportunity: number | null;
    intervention_priority: number | null;
    population: number | null;
    estimated_high_need_residents: number | null;
    benefit_index: number | null;
    recommended_scenario: OutreachScenario;
    scenario_comparison: OutreachScenario[];
    cost_note: string;
    benefit_note: string;
  };
  targets: OutreachTarget[];
  outreach: {
    email_subject: string;
    email_markdown: string;
    call_script: string;
    meeting_ask: string;
  };
  petition: {
    title: string;
    summary: string;
    body_markdown: string;
    goal_signatures: number;
    approval_required_before_submission: boolean;
  };
  flyer: {
    headline: string;
    subheadline: string;
    bullets: string[];
    stats: string[];
    call_to_action: string;
    qr_target_url: string;
    qr_svg: string;
    svg_url: string;
    theme: string;
  };
}
