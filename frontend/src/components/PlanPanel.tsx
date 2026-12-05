import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import type { PlanResponse } from '../types'
import { api, runApi } from '../services/api'

interface PlanPanelProps {
  geographyId: string | null
}

const stakeholderOptions = [
  ['community_org', 'Community organization'],
  ['city_county', 'City / county planner'],
  ['resident', 'Resident'],
  ['state', 'State / economic development'],
] as const

export function PlanPanel({ geographyId }: PlanPanelProps) {
  const [stakeholder, setStakeholder] = useState('community_org')
  const [language, setLanguage] = useState('en')
  const [plan, setPlan] = useState<PlanResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function generate() {
    if (!geographyId) return
    setLoading(true)
    setError(null)
    try {
      setPlan(await runApi(api.plan(geographyId, stakeholder, language)))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Plan generation failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="panel plan-panel">
      <div className="section-heading-row">
        <div>
          <p className="eyebrow">Evidence → action</p>
          <h2>Development plan</h2>
        </div>
        <span className="fallback-badge">template_fallback</span>
      </div>
      <div className="plan-controls">
        <label>
          Stakeholder
          <select value={stakeholder} onChange={(event) => setStakeholder(event.target.value)}>
            {stakeholderOptions.map(([value, label]) => <option value={value} key={value}>{label}</option>)}
          </select>
        </label>
        <label>
          Language
          <select value={language} onChange={(event) => setLanguage(event.target.value)}>
            <option value="en">English</option>
            <option value="es">Español</option>
          </select>
        </label>
        <button disabled={!geographyId || loading} onClick={generate}>
          {loading ? 'Generating…' : 'Generate plan'}
        </button>
      </div>
      {!geographyId && <p className="muted compact">Select a tract to generate a stakeholder-specific plan.</p>}
      {error && <div className="warning-box">{error}</div>}
      {plan && (
        <div className="plan-output">
          <div className="provenance">{plan.label}</div>
          <ReactMarkdown>{plan.markdown}</ReactMarkdown>
        </div>
      )}
    </section>
  )
}
