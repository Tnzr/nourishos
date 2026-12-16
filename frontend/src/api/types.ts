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


export type LeadStatusId = "new" | "researching" | "qualified" | "contacted" | "partner_engaged" | "rejected";

export interface LeadStatusEvent {
  schema_version: string;
  id: string;
  received_at: string;
  type: string;
  geography_id: string;
  status: LeadStatusId;
  actor: string;
  notes: string;
}

export interface LeadStatusSnapshot {
  schema_version: string;
  generated_at: string;
  statuses: Record<string, LeadStatusEvent>;
  counts: Record<string, number>;
  history: LeadStatusEvent[];
  persistence: {
    backend: string;
    write_enabled: boolean;
    database_configured: boolean;
    auth_required: boolean;
    path: string | null;
    boundary: string;
  };
  boundary: string;
  errors: string[];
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
  match_reasons: string[];
  why_now: string;
  verification_required: boolean;
  seeded_demo_record: boolean;
}

export type PartyConnectionAction = "update_rationale" | "approve_for_contact" | "defer" | "reject" | "record_introduction";
export type PartyConnectionStatus = "suggested" | "approved_for_contact" | "deferred" | "rejected" | "introduction_recorded";

export interface PartyConnectionEvent {
  schema_version: string;
  id: string;
  received_at: string;
  type: string;
  geography_id: string;
  party_id: string;
  action: PartyConnectionAction;
  status: PartyConnectionStatus;
  actor: string;
  notes: string;
  operator_rationale: string;
  rationale_event_id?: string;
  operator_rationale_updated_at?: string;
}

export interface PartyConnectionSnapshot {
  schema_version: string;
  generated_at: string;
  geography_id: string | null;
  connections: Record<string, PartyConnectionEvent>;
  counts: Record<string, number>;
  history: PartyConnectionEvent[];
  persistence: {
    backend: string;
    write_enabled: boolean;
    database_configured: boolean;
    auth_required: boolean;
    path: string | null;
    boundary: string;
  };
  boundary: string;
  errors: string[];
}

export interface CampaignLinks {
  schema_version: string;
  campaign_id: string;
  geography_id: string;
  native_intake_url: string;
  google_form_url: string | null;
  google_form_configured: boolean;
  qr_target_type: "native_intake" | "google_form" | string;
  qr_target_url: string;
  scan_tracking_url: string;
  human_readable_fallback_url: string;
  utm: {
    utm_source: string;
    utm_medium: string;
    utm_campaign: string;
    utm_content: string;
  };
  configuration_note: string;
  review_boundary: string;
}

export interface CampaignAnalytics {
  schema_version: string;
  geography_id: string;
  campaign_id: string;
  scan_events_total: number;
  scan_events_by_target: Record<string, number>;
  intake_events_total: number;
  intake_by_medium: Record<string, number>;
  scan_to_intake_conversion_rate_pct: number | null;
  conversion_scope: string;
  small_cell_threshold: number;
  small_cell_suppressed: boolean;
  privacy_note: string;
  persistence: {
    backend: string;
    write_enabled: boolean;
    database_configured: boolean;
    path: string | null;
    boundary: string;
  };
  errors: string[];
}


export interface OutreachReviewDecision {
  schema_version: string;
  id: string;
  received_at: string;
  type: string;
  geography_id: string;
  artifact_type: "packet" | "email" | "petition" | "flyer" | string;
  action: "approved" | "needs_changes" | "rejected" | string;
  actor: string;
  notes: string;
}

export interface OutreachReviewQueueArtifactState {
  artifact_type: string;
  status: "approved" | "needs_changes" | "rejected" | "unreviewed" | string;
  decision_count: number;
  last_decision: {
    id: string;
    received_at: string;
    action: string;
    actor: string;
    notes: string;
  } | null;
}

export interface OutreachReviewQueueItem {
  geography_id: string;
  lead_score: number | null;
  need_index: number | null;
  opportunity_index: number | null;
  queue_status: "needs_changes" | "blocked_by_rejection" | "partially_reviewed" | "unreviewed" | "ready_for_manual_handoff" | string;
  artifact_states: OutreachReviewQueueArtifactState[];
  approved_count: number;
  open_count: number;
  latest_decision: {
    id: string;
    received_at: string;
    action: string;
    actor: string;
    notes: string;
  } | null;
}

export interface OutreachReviewQueue {
  schema_version: string;
  generated_at: string;
  items: OutreachReviewQueueItem[];
  counts: Record<string, number>;
  artifact_counts: Record<string, Record<string, number>>;
  history: OutreachReviewDecision[];
  persistence: {
    backend: string;
    write_enabled: boolean;
    database_configured: boolean;
    auth_required: boolean;
    path: string | null;
    boundary: string;
  };
  boundary: string;
  errors: string[];
}

export interface OutreachReviewState {
  schema_version: string;
  generated_at: string;
  geography_id: string;
  artifact_states: Array<{
    artifact_type: string;
    status: string;
    decision_count: number;
    last_decision: OutreachReviewDecision | null;
  }>;
  approved_artifact_types: string[];
  all_artifacts_approved: boolean;
  history: OutreachReviewDecision[];
  persistence: {
    backend: string;
    write_enabled: boolean;
    database_configured: boolean;
    auth_required: boolean;
    path: string | null;
    boundary: string;
  };
  boundary: string;
  errors: string[];
}

export interface OutreachPacket {
  schema_version: string;
  generated_at: string;
  geography_id: string;
  region_label: string;
  deep_link: string;
  campaign: CampaignLinks;
  human_review_required: boolean;
  autonomy_boundary: string;
  investment_thesis: {
    headline: string;
    need_index: number | null;
    production_opportunity: number | null;
    intervention_priority: number | null;
    population: number | null;
    estimated_high_need_residents: number | null;
    poverty_rate: number | null;
    median_income: number | null;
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
    localized_svg_urls?: Record<string, string>;
    language_options?: Array<{ id: string; label: string }>;
    translation_boundary?: string;
    theme: string;
  };
}

/** Smart agentic roadmap API types (nourishos.smart_roadmap.v1). */
export type RoadmapStatus = "complete" | "in_progress" | "planned" | "blocked";
export type RoadmapExitStatus = "validated" | "in_progress" | "not_started" | "blocked";

export interface RoadmapEvidence {
  label: "Measured" | "Estimated" | "Projected" | "Modeled" | string;
  text: string;
  url?: string;
  local_exists?: boolean | null;
}

export interface RoadmapActivityEvent {
  schema_version?: string;
  id: string;
  ts: string;
  type: string;
  node: string;
  actor: string;
  text: string;
  details: Record<string, unknown>;
}

export interface RoadmapNode {
  id: string;
  kind: string;
  track: string;
  title: string;
  status: RoadmapStatus;
  scaffold_pct: number;
  exit_status: RoadmapExitStatus;
  owner: string;
  horizon: string;
  methodology: string;
  evidence: RoadmapEvidence[];
  exit_criteria: string[];
  effective_status: RoadmapStatus;
  effective_scaffold_pct: number;
  effective_exit_status: RoadmapExitStatus;
  progress_source: "activity_overlay" | "canonical_yaml" | string;
  activity_count: number;
  last_activity?: RoadmapActivityEvent | null;
  computed: {
    measured_evidence_count: number;
    missing_measured_local_evidence_count: number;
    overlaid_fields: string[];
  };
}

export interface RoadmapEdge {
  source: string;
  target: string;
  type: string;
  label?: string;
}

export interface ReadinessCheck {
  text: string;
  met: boolean;
  rationale: string;
}

export interface ReadinessGate {
  id: string;
  canonical_status: string;
  status: "ready" | "partial" | "blocked" | string;
  met_count: number;
  total_count: number;
  required_evidence: ReadinessCheck[];
}

export interface SentinelFinding {
  severity: "critical" | "warning" | "info" | string;
  code: string;
  message: string;
  recommendation?: string;
  node?: string;
  gate?: string;
}

export interface SentinelReport {
  generated_at: string;
  read_only: boolean;
  counts: Record<string, number>;
  findings: SentinelFinding[];
}

export interface RoadmapPersistence {
  mode: string;
  label: string;
  path: string;
  write_enabled: boolean;
  operator_token_configured: boolean;
  database_configured: boolean;
  fail_closed_when_database_configured: boolean;
}

export interface SmartRoadmap {
  schema_version: string;
  generated_at: string;
  topic: string;
  version: string;
  canonical_source: string;
  principles: string[];
  data_mode: string;
  nodes: RoadmapNode[];
  edges: RoadmapEdge[];
  readiness_gates: ReadinessGate[];
  activity: {
    events: RoadmapActivityEvent[];
    count: number;
    errors: string[];
    persistence: RoadmapPersistence;
  };
  activity_model: Record<string, unknown>;
  sentinel: SentinelReport;
}

export interface RoadmapActivityResponse {
  events: RoadmapActivityEvent[];
  count: number;
  errors: string[];
  persistence: RoadmapPersistence;
}

export interface RoadmapActivityPostResponse {
  event: RoadmapActivityEvent;
  persistence: RoadmapPersistence;
  review_boundary: string;
}

export type CommunityIntakeType =
  | "resident_need"
  | "organizer_interest"
  | "business_interest"
  | "asset_report"
  | "problem_report";

export interface CommunityIntakeInput {
  geography_id: string;
  intake_type: CommunityIntakeType;
  language: "en" | "es" | "ht";
  message: string;
  community_role?: string;
  contact?: string;
  contact_permission: boolean;
  consent_to_use: boolean;
  campaign?: Record<string, string>;
}

export interface CommunityIntakeSubmitResponse {
  submission: {
    id: string;
    received_at: string;
    review_state: string;
    geography_id: string;
    intake_type: string;
    language: string;
  };
  persistence: {
    backend: string;
    write_enabled: boolean;
    database_configured: boolean;
    path?: string | null;
    boundary: string;
  };
  review_boundary: string;
}

export interface CommunityIntakeSummary {
  schema_version: string;
  geography_id: string | null;
  total: number;
  by_type: Record<string, number>;
  by_language: Record<string, number>;
  by_review_state: Record<string, number>;
  latest_received_date: string | null;
  small_cell_threshold: number;
  small_cell_suppressed: boolean;
  contains_free_text_or_contact: boolean;
  privacy_note: string;
  errors: string[];
}
