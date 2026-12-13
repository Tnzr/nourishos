import { FormEvent, useEffect, useMemo, useState } from "react";
import { api, submitCommunityIntake } from "../api/client";
import type {
  CampaignLinks,
  CommunityIntakeSubmitResponse,
  CommunityIntakeSummary,
  CommunityIntakeType,
  EvidencePack,
} from "../api/types";

const INTAKE_TYPES: { id: CommunityIntakeType; label: string }[] = [
  { id: "resident_need", label: "Resident need" },
  { id: "organizer_interest", label: "Organizer interest" },
  { id: "business_interest", label: "Business interest" },
  { id: "asset_report", label: "Local asset report" },
  { id: "problem_report", label: "Problem report" },
];

function utmFromLocation(): Record<string, string> {
  const params = new URLSearchParams(window.location.search);
  const out: Record<string, string> = {};
  for (const key of ["utm_source", "utm_medium", "utm_campaign", "utm_content"]) {
    const value = params.get(key);
    if (value) out[key] = value;
  }
  return out;
}

function summaryLabel(key: string): string {
  return key.replaceAll("_", " ");
}

export default function CommunityIntakePage({ geoid, onOpenMap }: { geoid: string | null; onOpenMap: (geoid: string) => void }) {
  const [pack, setPack] = useState<EvidencePack | null>(null);
  const [campaign, setCampaign] = useState<CampaignLinks | null>(null);
  const [summary, setSummary] = useState<CommunityIntakeSummary | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [intakeType, setIntakeType] = useState<CommunityIntakeType>("resident_need");
  const [language, setLanguage] = useState<"en" | "es" | "ht">("en");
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

  if (!geoid) {
    return (
      <main className="intake-page">
        <section className="intake-card">
          <h2>Community intake</h2>
          <p className="api-error inline">No census tract was specified. Scan a campaign QR code or open a tract evidence link first.</p>
          <button className="ghost-btn" onClick={() => onOpenMap("")}>Open evidence map</button>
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
          <p className="eyebrow">NourishOS community intake</p>
          <h2>{pack?.geography.name ?? `Census tract ${geoid}`}</h2>
          <p>
            Report a food-access need, local asset, organizer interest or business interest. Submissions are review-gated
            operational intake — they do not trigger automated outreach, petition delivery or contact.
          </p>
        </div>
        <div className="intake-evidence" aria-label="Evidence snapshot">
          <div><span>Food sovereignty score</span><strong>{typeof sovereigntyScore === "number" ? sovereigntyScore : "N/A"}</strong></div>
          <div><span>Production opportunity</span><strong>{typeof opportunityScore === "number" ? opportunityScore : "N/A"}</strong></div>
          <div><span>Intake responses</span><strong>{summary?.total ?? 0}</strong></div>
        </div>
      </section>

      {loadError && <p className="api-error inline">Some campaign context could not be loaded: {loadError}</p>}

      <div className="intake-layout">
        <form className="intake-card intake-form" onSubmit={onSubmit}>
          <h3>Share local knowledge</h3>
          <p className="hint">
            Do not include sensitive personal, health, immigration or financial information. Contact is optional and is stored
            only when follow-up permission is explicitly granted.
          </p>

          <label>
            Intake type
            <select value={intakeType} onChange={(event) => setIntakeType(event.target.value as CommunityIntakeType)}>
              {INTAKE_TYPES.map((type) => <option key={type.id} value={type.id}>{type.label}</option>)}
            </select>
          </label>

          <label>
            Preferred language
            <select value={language} onChange={(event) => setLanguage(event.target.value as "en" | "es" | "ht")}>
              <option value="en">English</option>
              <option value="es">Español</option>
              <option value="ht">Kreyòl ayisyen</option>
            </select>
          </label>

          <label>
            Community role (optional)
            <input value={role} maxLength={120} onChange={(event) => setRole(event.target.value)} placeholder="resident, organizer, retailer…" />
          </label>

          <label>
            What should reviewers know?
            <textarea
              required
              minLength={10}
              maxLength={1200}
              rows={7}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Describe the need, asset, barrier or interest in your own words."
            />
          </label>

          <label className="checkbox-row">
            <input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} required />
            <span>I consent to NourishOS storing this report for community-pilot review and aggregate planning analysis.</span>
          </label>

          <label className="checkbox-row">
            <input type="checkbox" checked={contactPermission} onChange={(event) => setContactPermission(event.target.checked)} />
            <span>Optional: a human reviewer may contact me about this report.</span>
          </label>

          {contactPermission && (
            <label>
              Contact email or phone
              <input required maxLength={160} value={contact} onChange={(event) => setContact(event.target.value)} />
            </label>
          )}

          {submitError && <p className="api-error inline">{submitError}</p>}
          {submitted && (
            <p className="success-note">
              Received as unreviewed intake <code>{submitted.submission.id.slice(0, 8)}</code>. No automated contact or petition delivery was triggered.
            </p>
          )}

          <button className="primary-btn" type="submit" disabled={submitting || !consent || message.trim().length < 10}>
            {submitting ? "Submitting…" : "Submit for human review"}
          </button>
        </form>

        <aside className="intake-card intake-side">
          <h3>Campaign provenance</h3>
          <dl>
            <dt>Campaign</dt><dd><code>{campaign?.campaign_id ?? campaignParams.utm_campaign ?? "direct / unattributed"}</code></dd>
            <dt>QR target</dt><dd>{campaign?.qr_target_type === "google_form" ? "Google Forms pilot" : "Native intake"}</dd>
            <dt>Review boundary</dt><dd>{campaign?.review_boundary ?? "Human review required before action."}</dd>
          </dl>

          <h3>Aggregate responses</h3>
          {summary && summary.total > 0 && Object.keys(summary.by_type).length > 0 ? (
            <ul className="intake-counts">
              {Object.entries(summary.by_type).map(([key, count]) => (
                <li key={key}><span>{summaryLabel(key)}</span><strong>{count}</strong></li>
              ))}
            </ul>
          ) : summary && summary.total > 0 ? (
            <p className="hint">{summary.total} response{summary.total === 1 ? "" : "s"} recorded; detailed breakdowns are privacy-suppressed until enough reports exist.</p>
          ) : <p className="hint">No intake responses recorded for this tract yet.</p>}
          <p className="hint">{summary?.privacy_note ?? "Only aggregate counts are shown here."}</p>

          <button className="ghost-btn" type="button" onClick={() => onOpenMap(geoid)}>Review tract evidence map</button>
        </aside>
      </div>
    </main>
  );
}
