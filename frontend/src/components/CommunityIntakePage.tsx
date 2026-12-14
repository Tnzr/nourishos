import { FormEvent, useEffect, useMemo, useState } from "react";
import { api, submitCommunityIntake } from "../api/client";
import type {
  CampaignLinks,
  CommunityIntakeSubmitResponse,
  CommunityIntakeSummary,
  CommunityIntakeType,
  EvidencePack,
} from "../api/types";
import { INTAKE_COPY, formatCopy, type IntakeLanguage } from "./intakeCopy";

const INTAKE_TYPE_IDS: CommunityIntakeType[] = [
  "resident_need",
  "organizer_interest",
  "business_interest",
  "asset_report",
  "problem_report",
];

function initialLanguage(): IntakeLanguage {
  const browserLanguage = navigator.language.toLowerCase();
  if (browserLanguage.startsWith("es")) return "es";
  if (browserLanguage.startsWith("ht")) return "ht";
  return "en";
}

function utmFromLocation(): Record<string, string> {
  const params = new URLSearchParams(window.location.search);
  const out: Record<string, string> = {};
  for (const key of ["utm_source", "utm_medium", "utm_campaign", "utm_content"]) {
    const value = params.get(key);
    if (value) out[key] = value;
  }
  return out;
}

export default function CommunityIntakePage({ geoid, onOpenMap }: { geoid: string | null; onOpenMap: (geoid: string) => void }) {
  const [pack, setPack] = useState<EvidencePack | null>(null);
  const [campaign, setCampaign] = useState<CampaignLinks | null>(null);
  const [summary, setSummary] = useState<CommunityIntakeSummary | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [intakeType, setIntakeType] = useState<CommunityIntakeType>("resident_need");
  const [language, setLanguage] = useState<IntakeLanguage>(() => initialLanguage());
  const [role, setRole] = useState("");
  const [message, setMessage] = useState("");
  const [contact, setContact] = useState("");
  const [contactPermission, setContactPermission] = useState(false);
  const [consent, setConsent] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submitted, setSubmitted] = useState<CommunityIntakeSubmitResponse | null>(null);
  const campaignParams = useMemo(() => utmFromLocation(), []);

  useEffect(() => {
    const previousLang = document.documentElement.lang;
    document.documentElement.lang = language;
    return () => {
      document.documentElement.lang = previousLang || "en";
    };
  }, [language]);

  useEffect(() => {
    if (!geoid) return;
    let cancelled = false;
    setLoadError(null);
    void Promise.all([api.evidencePack(geoid), api.campaignLinks(geoid), api.intakeSummary(geoid)]).then((results) => {
      if (cancelled) return;
      const [packResult, campaignResult, summaryResult] = results;
      if (packResult.ok) setPack(packResult.value);
      if (campaignResult.ok) setCampaign(campaignResult.value);
      if (summaryResult.ok) setSummary(summaryResult.value);
      const firstError = [packResult, campaignResult, summaryResult].find((result) => !result.ok);
      if (firstError && !firstError.ok) setLoadError(firstError.error.detail);
    });
    return () => {
      cancelled = true;
    };
  }, [geoid]);

  async function refreshSummary() {
    if (!geoid) return;
    const result = await api.intakeSummary(geoid);
    if (result.ok) setSummary(result.value);
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    if (!geoid || submitting) return;
    setSubmitting(true);
    setSubmitError(null);
    const result = await submitCommunityIntake({
      geography_id: geoid,
      intake_type: intakeType,
      language,
      message,
      community_role: role || undefined,
      contact: contactPermission && contact ? contact : undefined,
      contact_permission: contactPermission,
      consent_to_use: consent,
      campaign: campaignParams,
    });
    setSubmitting(false);
    if (result.ok) {
      setSubmitted(result.value);
      setMessage("");
      setContact("");
      setContactPermission(false);
      setConsent(false);
      void refreshSummary();
    } else {
      setSubmitError(result.error.detail);
    }
  }

  const copy = INTAKE_COPY[language];

  if (!geoid) {
    return (
      <main className="intake-page">
        <section className="intake-card">
          <h2>{copy.noGeoidTitle}</h2>
          <p className="api-error inline">{copy.noGeoidError}</p>
          <button className="ghost-btn" onClick={() => onOpenMap("")}>{copy.openEvidenceMap}</button>
        </section>
      </main>
    );
  }

  const sovereigntyScore = pack?.derived_scores.score_food_sovereignty_score?.value;
  const opportunityScore = pack?.derived_scores.score_production_opportunity_score?.value;

  return (
    <main className="intake-page">
      <section className="intake-hero">
        <div>
          <p className="eyebrow">{copy.eyebrow}</p>
          <h2>{pack?.geography.name ?? formatCopy(copy.fallbackGeography, { geoid })}</h2>
          <p>{copy.heroIntro}</p>
        </div>
        <div className="intake-evidence" aria-label={copy.evidenceSnapshot}>
          <div><span>{copy.foodSovereigntyScore}</span><strong>{typeof sovereigntyScore === "number" ? sovereigntyScore : "N/A"}</strong></div>
          <div><span>{copy.productionOpportunity}</span><strong>{typeof opportunityScore === "number" ? opportunityScore : "N/A"}</strong></div>
          <div><span>{copy.intakeResponses}</span><strong>{summary?.total ?? 0}</strong></div>
        </div>
      </section>

      {loadError && <p className="api-error inline">{copy.loadErrorPrefix}: {loadError}</p>}

      <div className="intake-layout">
        <form className="intake-card intake-form" onSubmit={onSubmit}>
          <h3>{copy.shareLocalKnowledge}</h3>
          <p className="hint">{copy.privacyHint}</p>

          <label>
            {copy.preferredLanguage}
            <select value={language} onChange={(event) => setLanguage(event.target.value as IntakeLanguage)}>
              <option value="en">English</option>
              <option value="es">Español</option>
              <option value="ht">Kreyòl ayisyen</option>
            </select>
          </label>

          <label>
            {copy.intakeType}
            <select value={intakeType} onChange={(event) => setIntakeType(event.target.value as CommunityIntakeType)}>
              {INTAKE_TYPE_IDS.map((type) => <option key={type} value={type}>{copy.types[type]}</option>)}
            </select>
          </label>

          <label>
            {copy.communityRole}
            <input value={role} maxLength={120} onChange={(event) => setRole(event.target.value)} placeholder={copy.communityRolePlaceholder} />
          </label>

          <label>
            {copy.whatKnow}
            <textarea
              required
              minLength={10}
              maxLength={1200}
              rows={7}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder={copy.messagePlaceholder}
            />
          </label>

          <label className="checkbox-row">
            <input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} required />
            <span>{copy.consentLabel}</span>
          </label>

          <label className="checkbox-row">
            <input type="checkbox" checked={contactPermission} onChange={(event) => setContactPermission(event.target.checked)} />
            <span>{copy.contactPermissionLabel}</span>
          </label>

          {contactPermission && (
            <label>
              {copy.contactLabel}
              <input required maxLength={160} value={contact} onChange={(event) => setContact(event.target.value)} />
            </label>
          )}

          {submitError && <p className="api-error inline">{submitError}</p>}
          {submitted && (
            <p className="success-note">
              {formatCopy(copy.successReceived, { id: submitted.submission.id.slice(0, 8) })}
            </p>
          )}

          <button className="primary-btn" type="submit" disabled={submitting || !consent || message.trim().length < 10}>
            {submitting ? copy.submitting : copy.submit}
          </button>
        </form>

        <aside className="intake-card intake-side">
          <h3>{copy.campaignProvenance}</h3>
          <dl>
            <dt>{copy.campaign}</dt><dd><code>{campaign?.campaign_id ?? campaignParams.utm_campaign ?? copy.directUnattributed}</code></dd>
            <dt>{copy.qrTarget}</dt><dd>{campaign?.qr_target_type === "google_form" ? copy.googleFormsPilot : copy.nativeIntake}</dd>
            <dt>{copy.reviewBoundary}</dt><dd>{copy.defaultReviewBoundary}</dd>
          </dl>

          <h3>{copy.aggregateResponses}</h3>
          {summary && summary.total > 0 && Object.keys(summary.by_type).length > 0 ? (
            <ul className="intake-counts">
              {Object.entries(summary.by_type).map(([key, count]) => (
                <li key={key}><span>{copy.types[key as CommunityIntakeType] ?? key.replaceAll("_", " ")}</span><strong>{count}</strong></li>
              ))}
            </ul>
          ) : summary && summary.total > 0 ? (
            <p className="hint">{formatCopy(copy.breakdownSuppressed, { count: summary.total })}</p>
          ) : <p className="hint">{copy.noResponses}</p>}
          <p className="hint">{copy.onlyAggregateCounts}</p>

          <button className="ghost-btn" type="button" onClick={() => onOpenMap(geoid)}>{copy.reviewMap}</button>
        </aside>
      </div>
    </main>
  );
}
