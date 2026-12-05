import { Effect } from 'effect'
import type { FeatureCollection } from 'geojson'
import type { EvidencePack, GeographyListItem, PlanResponse, Summary } from '../types'

const API_BASE = import.meta.env.VITE_API_URL ?? ''

export class ApiError {
  readonly _tag = 'ApiError'
  constructor(readonly message: string) {}
}

const fetchJson = <T>(path: string, init?: RequestInit): Effect.Effect<T, ApiError> =>
  Effect.tryPromise({
    try: async () => {
      const response = await fetch(`${API_BASE}${path}`, {
        headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
        ...init,
      })
      if (!response.ok) {
        throw new Error(`${response.status} ${response.statusText}`)
      }
      return (await response.json()) as T
    },
    catch: (error) => new ApiError(error instanceof Error ? error.message : String(error)),
  })

export const api = {
  summary: (): Effect.Effect<Summary, ApiError> => fetchJson<Summary>('/api/summary'),
  geojson: (): Effect.Effect<FeatureCollection, ApiError> => fetchJson<FeatureCollection>('/api/geojson'),
  geographies: (): Effect.Effect<GeographyListItem[], ApiError> => fetchJson<GeographyListItem[]>('/api/geographies'),
  geography: (geoid: string): Effect.Effect<EvidencePack, ApiError> => fetchJson<EvidencePack>(`/api/geography/${geoid}`),
  plan: (geographyId: string, stakeholder: string, language: string): Effect.Effect<PlanResponse, ApiError> =>
    fetchJson<PlanResponse>('/api/plan', {
      method: 'POST',
      body: JSON.stringify({ geography_id: geographyId, stakeholder, language, focus: 'all' }),
    }),
}

export const runApi = <T>(effect: Effect.Effect<T, ApiError>): Promise<T> => Effect.runPromise(effect)
