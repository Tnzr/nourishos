import { useEffect, useState } from "react";
import type { EvidencePack } from "../api/types";
import { AUDIENCES, type AudienceId } from "../config";
import type { Result, PlanResponse } from "../api/client";

interface Props {
  pack: EvidencePack | null;
  loading: boolean;
  geoid: string | null;
  onPlan: (geoid: string, audience: string, language: string) => Promise<Result<PlanResponse>>;
}

const SCORE_ORDER = [
  "food_access_gap_score",
  "affordability_need_score",
  "nutrition_health_burden_score",
  "production_opportunity_score",
  "resilience_risk_score",
  "food_sovereignty_score",
  "intervention_priority_score",
];

const SCORE_LABELS: Record<string, string> = {
  food_access_gap_score: "Food Access Gap",
  affordability_need_score: "Affordability Need",
  nutrition_health_burden_score: "Nutrition-Health Burden",
  production_opportunity_score: "Production Opportunity",
  resilience_risk_score: "Resilience Risk",
  food_sovereignty_score: "Food Sovereignty Score",
  intervention_priority_score: "Intervention Priority",
};

export default function DetailPanel({ pack, loading, geoid, onPlan }: Props) {
  const [audience, setAudience] = useState<AudienceId>("community_org");
  const [language, setLanguage] = useState<"en" | "es">("en");
  const [plan, setPlan] = useState<PlanResponse | null>(null);
  const [planBusy, setPlanBusy] = useState(false);
  const [planError, setPlanError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setPlan(null);
    setPlanError(null);
    setCopied(false);
    setPlanBusy(false);
  }, [geoid]);

  async function generate() {
    if (!geoid) return;
    setPlanBusy(true);
    setPlanError(null);
    setCopied(false);
    const r = await onPlan(geoid, audience, language);
    setPlanBusy(false);
    if (r.ok) setPlan(r.value);
    else setPlanError("detail" in r.error ? r.error.detail : "plan request failed");
  }

  if (!geoid) {
    return (
      <aside className="panel panel-right">
        <h2>Geography detail</h2>
        <p className="hint">
          Click a tract on the map (or jump from the left panel). Original indicators appear beside
          normalized derived scores, with sources, vintages and missing-data flags.
        </p>
      </aside>
    );
  }

  const fs = pack?.derived_scores.food_sovereignty_score;
  const fsValue = typeof fs?.value === "number" ? fs.value : null;

  return (
    <aside className="panel panel-right">
      {loading && <p className="hint">Loading evidence pack…</p>}
      {pack && (
        <>
          <div className="detail-head">
            <h2>Tract {pack.geography.id}</h2>
            <span className="chip">{pack.geography.level}</span>
            <span className="chip">{pack.geography.county}, {pack.geography.state}</span>
          </div>

          <div className="score-hero">
            <div className="score-big">
              <span className="score-number">{fsValue ?? "N/A"}</span>
              <span className="score-label">Food Sovereignty Score (prototype)</span>
            </div>
            <div className="score-meta">
              <div>{pack.methodology.version}</div>
              <div>completeness {Math.round(pack.data_completeness_score)}%</div>
              <div className="hint">{pack.methodology.normalized_scale}</div>
            </div>
          </div>
          <p className="disclaimer">{pack.methodology.disclaimer}</p>

          <h3>Derived scores · original indicators</h3>
          <table className="evidence-table">
            <thead>
              <tr>
                <th>Indicator</th>
                <th>Original</th>
                <th>Derived (0–100)</th>
              </tr>
            </thead>
            <tbody>
              {SCORE_ORDER.map((key) => {
                const ds = pack.derived_scores[key];
                if (!ds) return null;
                return (
                  <tr key={key}>
                    <td>{SCORE_LABELS[key]}</td>
                    <td>—</td>
                    <td className={ds.value === "N/A" ? "na" : ""}>
                      {ds.value === "N/A" ? <span className="na-chip">N/A</span> : ds.value}
                    </td>
                  </tr>
                );
              })}
              {pack.indicators.map((ind) => (
                <tr key={ind.id}>
                  <td>
                    {ind.label}
                    <div className="hint">
                      {ind.source_id} · {ind.year} · {ind.confidence} confidence
                    </div>
                  </td>
                  <td>
                    {ind.raw_value}
                    <span className="unit"> {ind.unit}</span>
                  </td>
                  <td className={ind.normalized_value === "N/A" ? "na" : ""}>
                    {ind.normalized_value === "N/A" ? (
                      <span className="na-chip">N/A</span>
                    ) : (
                      Math.round(ind.normalized_value as number)
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {pack.missing_data.length > 0 && (
            <div className="missing-block">
              <h3>Missing data (never imputed to zero)</h3>
              <div className="missing-chips">
                {pack.missing_data.map((m) => (
                  <span key={m.id} className="na-chip" title={m.status}>
                    {m.label}: N/A
                  </span>
                ))}
              </div>
            </div>
          )}

          <h3>Caveats</h3>
          <ul className="caveats">
            {pack.caveats.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>

          <h3>Development plan</h3>
          <div className="plan-controls">
            <select value={audience} onChange={(e) => setAudience(e.target.value as AudienceId)}>
              {AUDIENCES.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.label}
                </option>
              ))}
            </select>
            <select value={language} onChange={(e) => setLanguage(e.target.value as "en" | "es")}>
              <option value="en">English</option>
              <option value="es">Español</option>
            </select>
            <button className="primary" onClick={() => void generate()} disabled={planBusy}>
              {planBusy ? "Generating…" : "Generate plan"}
            </button>
          </div>
          {planError && <p className="api-error inline">{planError}</p>}
          {plan && (
            <div className="plan-output">
              <div className="plan-meta">
                <span className={`provider-badge ${plan.meta.provider === "gemma" ? "provider-gemma" : "provider-fallback"}`}>
                  {plan.meta.provider === "gemma" ? "Gemma-generated" : "template_fallback (not Gemma)"}
                </span>
                <button
                  className="link-btn"
                  onClick={() => {
                    void navigator.clipboard.writeText(plan.plan_markdown);
                    setCopied(true);
                  }}
                >
                  {copied ? "Copied ✓" : "Copy markdown"}
                </button>
              </div>
              <pre className="plan-text">{plan.plan_markdown}</pre>
            </div>
          )}
        </>
      )}
    </aside>
  );
}
