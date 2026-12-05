import { useEffect, useMemo, useState } from 'react'
import { MapView } from './components/MapView'
import { DetailPanel } from './components/DetailPanel'
import { PlanPanel } from './components/PlanPanel'
import { api, runApi } from './services/api'
import type { EvidencePack, GeographyListItem, Summary } from './types'

export default function App() {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [geographies, setGeographies] = useState<GeographyListItem[]>([])
  const [activeLayer, setActiveLayer] = useState('score_food_access_gap_score')
  const [selectedGeoid, setSelectedGeoid] = useState<string | null>(null)
  const [evidence, setEvidence] = useState<EvidencePack | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([runApi(api.summary()), runApi(api.geographies())])
      .then(([summaryResult, geographyResult]) => {
        setSummary(summaryResult)
        setGeographies(geographyResult)
        if (summaryResult.layers.length > 0) setActiveLayer(summaryResult.layers[0].id)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load NourishOS API'))
  }, [])

  useEffect(() => {
    if (!selectedGeoid) return
    setDetailLoading(true)
    runApi(api.geography(selectedGeoid))
      .then(setEvidence)
      .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load evidence'))
      .finally(() => setDetailLoading(false))
  }, [selectedGeoid])

  const layer = useMemo(() => summary?.layers.find((item) => item.id === activeLayer) ?? summary?.layers[0], [summary, activeLayer])
  const priorityList = geographies.slice(0, 8)

  return (
    <div className="app-shell">
      <header className="hero-bar">
        <div className="brand-lockup">
          <div className="brand-mark">N</div>
          <div>
            <h1>NourishOS</h1>
            <p>Food Sovereignty Intelligence Platform</p>
          </div>
        </div>
        <div className="hero-meta">
          <span className="mode-chip">{summary?.mode_label ?? 'Loading demo mode…'}</span>
          <span>{summary?.geography.county ?? 'Miami-Dade'} · {summary?.geography.tract_count ?? '—'} tracts</span>
          <span>Methodology {summary?.methodology_version ?? 'prototype.v0.1'}</span>
        </div>
      </header>

      {error && <div className="fatal-error">{error}. Start the backend with <code>uvicorn backend.main:app --reload</code>.</div>}

      <main className="workspace-grid">
        <aside className="panel control-panel">
          <div className="section-heading-row">
            <div>
              <p className="eyebrow">Decision layers</p>
              <h2>Derived signals</h2>
            </div>
          </div>
          <div className="layer-list">
            {summary?.layers.map((item) => (
              <button
                key={item.id}
                className={`layer-card ${item.id === activeLayer ? 'active' : ''}`}
                onClick={() => setActiveLayer(item.id)}
              >
                <span className="layer-swatch" style={{ background: item.color }} />
                <span>
                  <strong>{item.label}</strong>
                  <small>{item.description}</small>
                </span>
              </button>
            ))}
          </div>

          <div className="section-title">Highest-priority tracts</div>
          <div className="priority-list">
            {priorityList.map((item, index) => (
              <button key={item.geography_id} className={`priority-row ${selectedGeoid === item.geography_id ? 'selected' : ''}`} onClick={() => setSelectedGeoid(item.geography_id)}>
                <span className="rank">{index + 1}</span>
                <span className="priority-name">{item.name}</span>
                <strong>{item.intervention_priority?.toFixed(1) ?? 'N/A'}</strong>
              </button>
            ))}
          </div>

          <div className="section-title">Data provenance</div>
          <div className="source-list">
            {(summary?.sources ?? []).slice(0, 5).map((source, index) => (
              <div className="source-item" key={String(source.source_id ?? index)}>
                <strong>{source.source_name ?? source.source_id ?? 'Public source'}</strong>
                <span>{source.publisher ?? 'Public dataset'} · {source.data_vintage ?? 'mixed vintage'}</span>
              </div>
            ))}
          </div>
        </aside>

        <section className="map-panel">
          <div className="map-overlay-card">
            <span className="live-dot" />
            <strong>{layer?.label ?? 'Loading layer'}</strong>
            <small>{layer?.description ?? ''}</small>
          </div>
          <MapView layer={activeLayer} color={layer?.color ?? '#f9c74f'} onSelect={setSelectedGeoid} />
        </section>

        <div className="right-stack">
          <DetailPanel evidence={evidence} loading={detailLoading} />
          <PlanPanel geographyId={selectedGeoid} />
        </div>
      </main>
    </div>
  )
}
