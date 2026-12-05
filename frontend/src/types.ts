export interface LayerDef {
  id: string
  label: string
  kind: 'need' | 'capacity'
  description: string
  color: string
}

export interface SourceInfo {
  source_id?: string
  source_name?: string
  publisher?: string
  data_vintage?: string
  url?: string
  [key: string]: unknown
}

export interface Summary {
  product: string
  subtitle: string
  mode: string
  mode_label: string
  methodology_version: string
  geography: { state: string; county: string; tract_count: number }
  layers: LayerDef[]
  sources: SourceInfo[]
  top_priority: Array<{ geography_id: string; name: string; score: number | null }>
}

export interface GeographyListItem {
  geography_id: string
  name: string
  population: number | null
  intervention_priority: number | null
  food_sovereignty: number | null
  data_completeness: number | null
}

export interface Indicator {
  id: string
  label: string
  raw_value: number | 'N/A'
  unit: string
  normalized_value: number | 'N/A'
  source_id: string
  confidence: string
  year: string
}

export interface DerivedScore {
  value: number | null
  label: string
  interpretation: string
  kind: 'need' | 'capacity'
}

export interface EvidencePack {
  schema_version: string
  geography: { id: string; level: string; name: string; state: string; county: string }
  methodology: { version: string; normalized_scale: string; disclaimer: string }
  indicators: Indicator[]
  derived_scores: Record<string, DerivedScore>
  sources: SourceInfo[]
  missing_data: Array<{ id: string; label: string; status: string }>
  caveats: string[]
  data_completeness_score: number | null
  generated_at: string
}

export interface PlanResponse {
  markdown: string
  provider: string
  model: string | null
  label: string
  generated_at: string
}
