import type { EvidencePack } from '../types'

interface DetailPanelProps {
  evidence: EvidencePack | null
  loading: boolean
}

const scoreOrder = [
  'food_access_gap',
  'affordability_need',
  'nutrition_health_burden',
  'production_opportunity',
  'resilience_risk',
  'food_sovereignty',
  'intervention_priority',
]

export function DetailPanel({ evidence, loading }: DetailPanelProps) {
  if (loading) return <section className="panel detail-panel"><div className="empty-state">Loading evidence pack…</div></section>
  if (!evidence) {
    return (
      <section className="panel detail-panel">
        <div className="empty-state">
          <span className="empty-icon">◎</span>
          <h3>Select a tract</h3>
          <p>Click the map or priority list to inspect original indicators, derived signals, caveats and action plans.</p>
        </div>
      </section>
    )
  }

  return (
    <section className="panel detail-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Evidence panel</p>
          <h2>{evidence.geography.name}</h2>
          <p className="muted">GEOID {evidence.geography.id} · {evidence.geography.county}, {evidence.geography.state}</p>
        </div>
        <div className="completeness-ring">
          <strong>{formatScore(evidence.data_completeness_score)}%</strong>
          <span>complete</span>
        </div>
      </div>

      <div className="methodology-note">
        <strong>{evidence.methodology.version}</strong> · {evidence.methodology.normalized_scale}
      </div>

      <div className="score-grid">
        {scoreOrder.map((key) => {
          const score = evidence.derived_scores[key]
          if (!score) return null
          return (
            <div className={`score-card ${score.kind}`} key={key}>
              <span>{score.label}</span>
              <strong>{formatScore(score.value)}</strong>
              <small>{score.interpretation}</small>
            </div>
          )
        })}
      </div>

      <div className="section-title">Original indicators beside normalized signals</div>
      <div className="indicator-table-wrap">
        <table className="indicator-table">
          <thead>
            <tr><th>Indicator</th><th>Original</th><th>Normalized</th><th>Source</th></tr>
          </thead>
          <tbody>
            {evidence.indicators.map((indicator) => (
              <tr key={indicator.id} className={indicator.raw_value === 'N/A' ? 'missing-row' : ''}>
                <td>{indicator.label}</td>
                <td>{formatValue(indicator.raw_value)} <small>{indicator.unit}</small></td>
                <td>{formatValue(indicator.normalized_value)}</td>
                <td><span className="source-pill">{indicator.source_id.replaceAll('_', ' ')}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {evidence.missing_data.length > 0 && (
        <div className="warning-box">
          <strong>Missing data remains N/A, never zero:</strong> {evidence.missing_data.map((item) => item.label).slice(0, 5).join(', ')}{evidence.missing_data.length > 5 ? ` +${evidence.missing_data.length - 5} more` : ''}
        </div>
      )}

      <div className="caveats">
        {evidence.caveats.map((caveat) => <p key={caveat}>• {caveat}</p>)}
      </div>
    </section>
  )
}

function formatScore(value: number | null | undefined) {
  if (value === null || value === undefined || Number.isNaN(value)) return 'N/A'
  return value.toFixed(1).replace(/\.0$/, '')
}

function formatValue(value: number | 'N/A') {
  if (value === 'N/A' || value === null || value === undefined) return 'N/A'
  return Math.abs(value) >= 1000 ? value.toLocaleString(undefined, { maximumFractionDigits: 0 }) : value.toFixed(1).replace(/\.0$/, '')
}
