import { useEffect, useState } from "react";
import { api, apiUrl, postOutreachReview, postPartyConnection } from "../api/client";
import type { CampaignAnalytics, OutreachPacket, OutreachReviewState, PartyConnectionAction, PartyConnectionSnapshot } from "../api/types";

function downloadText(filename: string, text: string, type = "text/markdown;charset=utf-8") {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

async function copyText(text: string) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}

function fmt(value: number | null | undefined, suffix = ""): string {
  return value === null || value === undefined ? "N/A" : `${Math.round(value).toLocaleString()}${suffix}`;
}

const CONNECTION_STATUS_LABELS: Record<string, string> = {
  suggested: "suggested",
  approved_for_contact: "approved for contact",
  deferred: "deferred",
  rejected: "rejected",
  introduction_recorded: "introduction recorded",
};

function packetIntakeUrl(packet: OutreachPacket): string {
  try {
    const url = new URL(packet.campaign.human_readable_fallback_url, window.location.origin);
    url.searchParams.set("utm_source", "nourishos_app");
    url.searchParams.set("utm_medium", "outreach_packet");
    url.searchParams.set("utm_campaign", packet.campaign.campaign_id);
    url.searchParams.set("utm_content", "packet_link");
    return url.toString();
  } catch {
    return packet.campaign.human_readable_fallback_url;
  }
}

export default function OutreachPacketView({ geoid }: { geoid: string }) {
  const [packet, setPacket] = useState<OutreachPacket | null>(null);
  const [analytics, setAnalytics] = useState<CampaignAnalytics | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState<string | null>(null);
  const [flyerLanguage, setFlyerLanguage] = useState("en");
  const [review, setReview] = useState<OutreachReviewState | null>(null);
  const [reviewError, setReviewError] = useState<string | null>(null);
  const [reviewNotice, setReviewNotice] = useState<string | null>(null);
  const [reviewArtifact, setReviewArtifact] = useState("packet");
  const [reviewActor, setReviewActor] = useState("");
  const [reviewNotes, setReviewNotes] = useState("");
  const [operatorToken, setOperatorToken] = useState("");
  const [reviewBusy, setReviewBusy] = useState(false);
  const [connections, setConnections] = useState<PartyConnectionSnapshot | null>(null);
  const [connectionsLoaded, setConnectionsLoaded] = useState(false);
  const [connectionError, setConnectionError] = useState<string | null>(null);
  const [connectionNotice, setConnectionNotice] = useState<string | null>(null);
  const [connectionInputs, setConnectionInputs] = useState<Record<string, { rationale: string; notes: string }>>({});
  const [connectionBusy, setConnectionBusy] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setPacket(null);
    setAnalytics(null);
    setError(null);
    setFlyerLanguage("en");
    void Promise.all([
      api.outreachPacket(geoid),
      api.campaignAnalytics(geoid),
      api.outreachReview(geoid),
      api.partyConnections(geoid),
    ]).then(([packetResult, analyticsResult, reviewResult, connectionResult]) => {
      if (cancelled) return;
      if (packetResult.ok) setPacket(packetResult.value);
      else setError(packetResult.error.detail);
      if (analyticsResult.ok) setAnalytics(analyticsResult.value);
      if (reviewResult.ok) {
        setReview(reviewResult.value);
        setReviewError(null);
      } else {
        setReview(null);
        setReviewError(reviewResult.error.detail);
      }
      if (connectionResult.ok && connectionResult.value.errors.length === 0) {
        setConnections(connectionResult.value);
        setConnectionsLoaded(true);
        setConnectionError(null);
      } else {
        setConnections(null);
        setConnectionsLoaded(false);
        setConnectionError(
          connectionResult.ok
            ? `party connection store reported read errors: ${connectionResult.value.errors.join("; ")}`
            : connectionResult.error.detail,
        );
      }
    });
    return () => {
      cancelled = true;
    };
  }, [geoid]);

  if (error) return <p className="api-error inline">Outreach packet unavailable: {error}</p>;
  if (!packet) return <p className="hint">Generating evidence-bound outreach packet…</p>;

  const thesis = packet.investment_thesis;
  const scenario = thesis.recommended_scenario;
  const intakeUrl = packetIntakeUrl(packet);
  const flyerUrls = packet.flyer.localized_svg_urls ?? { en: packet.flyer.svg_url };
  const flyerUrl = apiUrl(flyerUrls[flyerLanguage] ?? packet.flyer.svg_url);
  const flyerLanguages = packet.flyer.language_options ?? [{ id: "en", label: "English" }];
  const copy = async (label: string, text: string) => {
    setCopied((await copyText(text)) ? label : "copy failed");
    window.setTimeout(() => setCopied(null), 1800);
  };

  const loadReview = async () => {
    setReviewBusy(true);
    const result = await api.outreachReview(geoid, operatorToken);
    setReviewBusy(false);
    if (result.ok) {
      setReview(result.value);
      setReviewError(null);
    } else {
      setReview(null);
      setReviewError(result.error.detail);
    }
  };

  const decide = async (action: "approved" | "needs_changes" | "rejected") => {
    setReviewBusy(true);
    setReviewNotice(null);
    const result = await postOutreachReview(
      geoid,
      { artifact_type: reviewArtifact, action, actor: reviewActor || "local operator", notes: reviewNotes },
      operatorToken,
    );
    setReviewBusy(false);
    if (result.ok) {
      setReview(result.value.review);
      setReviewError(null);
      setReviewNotice(`Review decision recorded: ${reviewArtifact} ${action.replace("_", " ")}. No outreach was sent.`);
      setReviewNotes("");
    } else {
      setReviewError(result.error.detail);
    }
  };

  const connectionInput = (targetId: string) => connectionInputs[targetId] ?? { rationale: "", notes: "" };

  const updateConnectionInput = (targetId: string, field: "rationale" | "notes", value: string) => {
    setConnectionInputs((prev) => ({
      ...prev,
      [targetId]: { ...(prev[targetId] ?? { rationale: "", notes: "" }), [field]: value },
    }));
  };

  const loadConnections = async () => {
    setConnectionBusy(true);
    setConnectionsLoaded(false);
    const result = await api.partyConnections(geoid, operatorToken);
    setConnectionBusy(false);
    if (result.ok && result.value.errors.length === 0) {
      setConnections(result.value);
      setConnectionsLoaded(true);
      setConnectionError(null);
    } else {
      setConnections(null);
      setConnectionError(
        result.ok
          ? `party connection store reported read errors: ${result.value.errors.join("; ")}`
          : result.error.detail,
      );
    }
  };

  const decideConnection = async (targetId: string, action: PartyConnectionAction) => {
    const input = connectionInput(targetId);
    setConnectionBusy(true);
    setConnectionNotice(null);
    const result = await postPartyConnection(
      geoid,
      targetId,
      {
        action,
        actor: reviewActor || "local operator",
        notes: input.notes,
        operator_rationale: input.rationale,
      },
      operatorToken,
    );
    setConnectionBusy(false);
    if (result.ok && result.value.party_connections.errors.length === 0) {
      setConnections(result.value.party_connections);
      setConnectionsLoaded(true);
      setConnectionError(null);
      setConnectionNotice("Connection workflow event recorded. No contact or introduction was sent automatically.");
      setConnectionInputs((prev) => {
        const next = { ...prev };
        delete next[targetId];
        return next;
      });
    } else {
      setConnections(null);
      setConnectionsLoaded(false);
      setConnectionError(
        result.ok
          ? `party connection store reported read errors after write: ${result.value.party_connections.errors.join("; ")}`
          : result.error.detail,
      );
    }
  };

  return (
    <section className="outreach-packet" aria-label={`Outreach packet for ${packet.region_label}`}>
      <div className="outreach-head">
        <div>
          <h3>{thesis.headline}</h3>
          <p className="hint">{packet.region_label} · generated {new Date(packet.generated_at).toLocaleString()}</p>
        </div>
        <span className="review-badge">Human review required</span>
      </div>

      <div className="thesis-grid">
        <div><span>Need</span><strong>{thesis.need_index ?? "N/A"}</strong></div>
        <div><span>Opportunity</span><strong>{thesis.production_opportunity ?? "N/A"}</strong></div>
        <div><span>Benefit index</span><strong>{thesis.benefit_index ?? "N/A"}</strong></div>
        <div><span>Population</span><strong>{fmt(thesis.population)}</strong></div>
        <div><span>High-need residents</span><strong>{fmt(thesis.estimated_high_need_residents)}</strong></div>
      </div>

      <div className="scenario-card">
        <h4>Recommended investment thesis</h4>
        <strong>{scenario.label}</strong>
        <p>{scenario.fit_reason}</p>
        <div className="scenario-meta">
          <span>{scenario.capital_cost_label}</span>
          <span>{scenario.time_to_launch}</span>
          <span>benefit-cost index {scenario.benefit_cost_index}</span>
        </div>
      </div>

      <details className="scenario-table-wrap">
        <summary>Compare intervention scenarios</summary>
        <table className="scenario-table">
          <thead>
            <tr><th>Scenario</th><th>Cost</th><th>Launch</th><th>B/C index</th></tr>
          </thead>
          <tbody>
            {thesis.scenario_comparison.map((s) => (
              <tr key={s.id} className={s.id === scenario.id ? "scenario-selected" : ""}>
                <td>{s.label}</td><td>{s.capital_cost_label}</td><td>{s.time_to_launch}</td><td>{s.benefit_cost_index}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="hint">{thesis.cost_note}</p>
        <p className="hint">{thesis.benefit_note}</p>
      </details>

      <div className="scenario-card review-console">
        <h4>Outreach approval console</h4>
        {review ? (
          <>
            <div className="review-state-grid" aria-label="Artifact review states">
              {review.artifact_states.map((state) => (
                <span key={state.artifact_type} className={`review-state review-${state.status}`}>
                  {state.artifact_type}: {state.status.replace("_", " ")}
                </span>
              ))}
            </div>
            {review.artifact_states.some((state) => state.status !== "approved" && state.status !== "unreviewed" && state.last_decision?.notes) && (
              <div className="review-feedback">
                <strong>Reviewer feedback</strong>
                {review.artifact_states
                  .filter((state) => state.status !== "approved" && state.status !== "unreviewed" && state.last_decision?.notes)
                  .map((state) => {
                    const decision = state.last_decision;
                    return decision ? (
                      <p key={state.artifact_type}>
                        {state.artifact_type}: {decision.notes} <span>— {decision.actor}, {new Date(decision.received_at).toLocaleString()}</span>
                      </p>
                    ) : null;
                  })}
              </div>
            )}
            {review.all_artifacts_approved && <p className="review-approved-note">All artifact types are approved for operator use; external delivery still requires a separate human action.</p>}
          </>
        ) : (
          <p className="hint">Review state unavailable{reviewError ? `: ${reviewError}` : "."}</p>
        )}
        <div className="review-form">
          <label>
            Artifact
            <select value={reviewArtifact} onChange={(event) => setReviewArtifact(event.target.value)}>
              <option value="packet">packet</option>
              <option value="email">email</option>
              <option value="petition">petition</option>
              <option value="flyer">flyer</option>
            </select>
          </label>
          <label>
            Reviewer
            <input value={reviewActor} onChange={(event) => setReviewActor(event.target.value)} placeholder="local operator" maxLength={120} />
          </label>
          <label>
            Operator token
            <input value={operatorToken} onChange={(event) => setOperatorToken(event.target.value)} type="password" placeholder="only if required" autoComplete="off" />
          </label>
          <label className="review-notes-field">
            Notes
            <textarea value={reviewNotes} onChange={(event) => setReviewNotes(event.target.value)} rows={2} maxLength={1000} placeholder="required when requesting changes or rejecting" />
          </label>
        </div>
        <div className="review-actions">
          <button type="button" className="ghost-btn" disabled={reviewBusy} onClick={() => void decide("approved")}>Approve</button>
          <button type="button" className="ghost-btn" disabled={reviewBusy} onClick={() => void decide("needs_changes")}>Request changes</button>
          <button type="button" className="ghost-btn" disabled={reviewBusy} onClick={() => void decide("rejected")}>Reject</button>
          <button type="button" className="ghost-btn" disabled={reviewBusy} onClick={() => void loadReview()}>Reload state</button>
        </div>
        {reviewNotice && <p className="copy-note">{reviewNotice}</p>}
        {reviewError && review && <p className="api-error inline">{reviewError}</p>}
        <p className="hint">Decisions are append-only workflow records. Approving an artifact never sends email, publishes a flyer or submits a petition automatically.</p>
      </div>

      {analytics && (
        <div className="scenario-card campaign-analytics">
          <h4>Campaign response analytics</h4>
          <div className="scenario-meta" aria-label="Campaign response totals">
            <span>{analytics.scan_events_total} scan{analytics.scan_events_total === 1 ? "" : "s"}</span>
            <span>{analytics.intake_events_total} intake response{analytics.intake_events_total === 1 ? "" : "s"}</span>
            <span>{analytics.scan_to_intake_conversion_rate_pct === null ? "conversion privacy-suppressed" : `${analytics.scan_to_intake_conversion_rate_pct}% scan-to-intake`}</span>
          </div>
          <p>{analytics.privacy_note}</p>
        </div>
      )}

      <div className="targets">
        <div className="target-head">
          <h4>Seeded party matches</h4>
          <button type="button" className="link-btn" disabled={connectionBusy} onClick={() => void loadConnections()}>Reload connections</button>
        </div>
        {connectionError && <p className="api-error inline">Party connection state unavailable: {connectionError}. Enter a valid operator token and reload before recording workflow actions.</p>}
        {!connectionsLoaded && !connectionError && <p className="hint">Loading shared party connection state…</p>}
        {packet.targets.slice(0, 4).map((target) => {
          const state = connections?.connections[target.id];
          const input = connectionInput(target.id);
          const status = state?.status ?? "suggested";
          const statusText = connectionsLoaded ? CONNECTION_STATUS_LABELS[status] ?? status : "connection state unavailable";
          const statusClass = connectionsLoaded ? `connection-status connection-${status}` : "connection-status";
          return (
            <div className="target" key={target.id}>
              <div><strong>{target.name}</strong><span>{target.fit_score}</span></div>
              <p>{target.type} · {target.role}</p>
              <ul className="match-reason-list">
                {target.match_reasons.map((reason) => <li key={reason}>{reason}</li>)}
              </ul>
              {state?.operator_rationale && (
                <p className="operator-rationale">
                  <strong>Operator rationale:</strong> {state.operator_rationale}
                  {state.operator_rationale_updated_at && ` · updated ${new Date(state.operator_rationale_updated_at).toLocaleString()}`}
                </p>
              )}
              <details className="connection-workflow">
                <summary>
                  Connection workflow · <span className={statusClass}>{statusText}</span>
                </summary>
                <label>
                  Edit match rationale
                  <textarea
                    value={input.rationale}
                    onChange={(event) => updateConnectionInput(target.id, "rationale", event.target.value)}
                    rows={2}
                    maxLength={1000}
                    placeholder="operator-adjusted reason this party fits the tract"
                  />
                </label>
                <label>
                  Workflow notes
                  <textarea
                    value={input.notes}
                    onChange={(event) => updateConnectionInput(target.id, "notes", event.target.value)}
                    rows={2}
                    maxLength={1000}
                    placeholder="required for rejection or recording an introduction"
                  />
                </label>
                <div className="connection-actions">
                  <button type="button" className="ghost-btn" disabled={connectionBusy || !connectionsLoaded || !input.rationale.trim()} onClick={() => void decideConnection(target.id, "update_rationale")}>Save rationale</button>
                  <button type="button" className="ghost-btn" disabled={connectionBusy || !connectionsLoaded} onClick={() => void decideConnection(target.id, "approve_for_contact")}>Approve for contact</button>
                  <button type="button" className="ghost-btn" disabled={connectionBusy || !connectionsLoaded} onClick={() => void decideConnection(target.id, "defer")}>Defer</button>
                  <button type="button" className="ghost-btn" disabled={connectionBusy || !connectionsLoaded || !input.notes.trim()} onClick={() => void decideConnection(target.id, "reject")}>Reject</button>
                  <button type="button" className="ghost-btn" disabled={connectionBusy || !connectionsLoaded || !input.notes.trim()} onClick={() => void decideConnection(target.id, "record_introduction")}>Record introduction</button>
                </div>
                {state && (
                  <p className="hint">
                    Last event: {state.action.replaceAll("_", " ")} by {state.actor} · {new Date(state.received_at).toLocaleString()}
                    {state.notes ? ` — ${state.notes}` : ""}
                  </p>
                )}
              </details>
            </div>
          );
        })}
        {connectionNotice && <p className="copy-note">{connectionNotice}</p>}
        <p className="hint">Demo seeds only: verify the current office, contact and authority before outreach. Approval never sends contact automatically; introduction records are self-reported workflow state, not proof of partner engagement.</p>
      </div>

      <div className="artifact-actions">
        <button className="ghost-btn" onClick={() => void copy("email", packet.outreach.email_markdown)}>
          Copy outreach email
        </button>
        <button className="ghost-btn" onClick={() => void copy("petition", packet.petition.body_markdown)}>
          Copy petition draft
        </button>
        <button
          className="ghost-btn"
          onClick={() => downloadText(`nourishos-petition-${geoid}.md`, `# ${packet.petition.title}\n\n${packet.petition.body_markdown}`)}
        >
          Download petition
        </button>
        <a className="ghost-btn artifact-link" href={flyerUrl} download={`nourishos-flyer-${geoid}-${flyerLanguage}.svg`}>
          Download flyer SVG
        </a>
        <a className="ghost-btn artifact-link" href={intakeUrl}>
          Open community intake
        </a>
      </div>
      <label className="flyer-language-picker">
        Flyer language
        <select value={flyerLanguage} onChange={(event) => setFlyerLanguage(event.target.value)}>
          {flyerLanguages.map((language) => (
            <option key={language.id} value={language.id}>{language.label}</option>
          ))}
        </select>
      </label>
      {flyerLanguage !== "en" && packet.flyer.translation_boundary && (
        <p className="hint">{packet.flyer.translation_boundary}</p>
      )}
      <p className="hint">
        QR target: {packet.campaign.qr_target_type === "google_form" ? "Google Forms pilot" : "native intake"} · fallback{" "}
        <code>{packet.campaign.human_readable_fallback_url}</code>
      </p>
      {copied && <p className="copy-note">{copied === "copy failed" ? "Copy failed" : `${copied} copied`}</p>}

      <details className="flyer-preview">
        <summary>Preview personalized flyer + QR code</summary>
        <img src={flyerUrl} alt={`Personalized NourishOS flyer for ${packet.region_label}`} />
        <p className="hint">QR records a privacy-minimal scan event, then opens this tract's configured intake target in the selected flyer language. Goal: {packet.petition.goal_signatures} signatures.</p>
      </details>

      <p className="autonomy-note">{packet.autonomy_boundary}</p>
    </section>
  );
}
