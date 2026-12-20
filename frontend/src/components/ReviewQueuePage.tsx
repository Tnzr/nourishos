import { useEffect, useMemo, useState } from "react";
import { api, postOutreachReview } from "../api/client";
import type { OutreachReviewQueue, OutreachReviewQueueItem } from "../api/types";

const QUEUE_STATUS_LABELS: Record<string, string> = {
  needs_changes: "Needs changes",
  blocked_by_rejection: "Blocked by rejection",
  partially_reviewed: "Partially reviewed",
  unreviewed: "Unreviewed",
  ready_for_manual_handoff: "Ready for manual handoff",
};

const ARTIFACT_ORDER = ["packet", "email", "petition", "flyer"];

type ReviewAction = "approved" | "needs_changes" | "rejected";

interface Props {
  onOpenLead: (geoid: string) => void;
}

function statusLabel(status: string): string {
  return QUEUE_STATUS_LABELS[status] ?? status.replaceAll("_", " ");
}

export default function ReviewQueuePage({ onOpenLead }: Props) {
  const [queue, setQueue] = useState<OutreachReviewQueue | null>(null);
  const [queueLoaded, setQueueLoaded] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [operatorToken, setOperatorToken] = useState("");
  const [reviewActor, setReviewActor] = useState("");
  const [reviewNotes, setReviewNotes] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [artifactFilter, setArtifactFilter] = useState("all");
  const [search, setSearch] = useState("");

  const loadQueue = async () => {
    setBusy(true);
    setQueueLoaded(false);
    const result = await api.outreachReviewQueue(25, operatorToken);
    setBusy(false);
    if (result.ok && result.value.errors.length === 0) {
      setQueue(result.value);
      setQueueLoaded(true);
      setError(null);
    } else {
      setQueue(null);
      setError(
        result.ok
          ? `review store reported read errors: ${result.value.errors.join("; ")}`
          : result.error.detail,
      );
    }
  };

  useEffect(() => {
    void loadQueue();
    // Initial load intentionally uses the empty token; operators can enter one and reload.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const writesEnabled = queueLoaded && queue?.persistence.write_enabled === true;

  const filteredItems = useMemo(() => {
    const query = search.trim().toLowerCase();
    return (queue?.items ?? []).filter((item) => {
      if (statusFilter !== "all" && item.queue_status !== statusFilter) return false;
      if (query && !item.geography_id.toLowerCase().includes(query)) return false;
      return true;
    });
  }, [queue, search, statusFilter]);

  const decide = async (item: OutreachReviewQueueItem, artifactType: string, action: ReviewAction) => {
    setBusy(true);
    setNotice(null);
    setError(null);
    const result = await postOutreachReview(
      item.geography_id,
      { artifact_type: artifactType, action, actor: reviewActor || "local operator", notes: reviewNotes },
      operatorToken,
    );
    if (!result.ok) {
      setBusy(false);
      setError(result.error.detail);
      return;
    }
    await loadQueue();
    setReviewNotes("");
    setNotice(`Review decision recorded for ${artifactType} in ${item.geography_id}. No outreach was sent.`);
  };

  return (
    <main className="roadmap-page review-queue-page">
      <div className="roadmap-hero">
        <div>
          <p className="eyebrow">Operator workflow</p>
          <h1>Cross-geography outreach approval queue</h1>
          <p>
            Review packet, email, petition and flyer states across the highest-ranked leads. Approval is only a manual handoff decision; NourishOS never sends outreach or publishes artifacts automatically.
          </p>
        </div>
        <div className="hero-meta">
          {queue && <span className="chip">{queue.items.length} ranked leads</span>}
          {queue && <span className="chip">{queue.persistence.backend.replaceAll("_", " ")}</span>}
          <button type="button" className="ghost-btn hero-refresh" disabled={busy} onClick={() => void loadQueue()}>Reload queue</button>
        </div>
      </div>

      {queue && (
        <div className="roadmap-kpis queue-kpis" aria-label="Queue status counts">
          {Object.entries(queue.counts).map(([status, count]) => (
            <div key={status}><span>{statusLabel(status)}</span><strong>{count}</strong></div>
          ))}
        </div>
      )}

      <div className="roadmap-controls queue-controls">
        <label>
          Reviewer
          <input value={reviewActor} onChange={(event) => setReviewActor(event.target.value)} placeholder="local operator" maxLength={120} />
        </label>
        <label>
          Operator token
          <input value={operatorToken} onChange={(event) => setOperatorToken(event.target.value)} type="password" autoComplete="off" placeholder="only if required" />
        </label>
        <label className="roadmap-search">
          Notes applied to next decision
          <input value={reviewNotes} onChange={(event) => setReviewNotes(event.target.value)} maxLength={1000} placeholder="required for request-changes or reject" />
        </label>
        <label>
          Queue status
          <select value={statusFilter} onChange={(event) => setStatusFilter(event.target.value)}>
            <option value="all">All statuses</option>
            {Object.keys(queue?.counts ?? {}).map((status) => <option key={status} value={status}>{statusLabel(status)}</option>)}
          </select>
        </label>
        <label>
          Artifact
          <select value={artifactFilter} onChange={(event) => setArtifactFilter(event.target.value)}>
            <option value="all">All artifacts</option>
            {ARTIFACT_ORDER.map((artifact) => <option key={artifact} value={artifact}>{artifact}</option>)}
          </select>
        </label>
        <label>
          GEOID search
          <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="12086…" />
        </label>
      </div>

      {queue && !queue.persistence.write_enabled && (
        <p className="api-error inline queue-error">Outreach review writes are disabled for this deployment mode. The queue is read-only until write access is enabled.</p>
      )}
      {error && <p className="api-error inline queue-error">{error}. Enter a valid operator token and reload before recording decisions.</p>}
      {notice && <p className="copy-note queue-notice">{notice}</p>}
      {!queueLoaded && !error && <p className="roadmap-loading">Loading outreach review queue…</p>}

      {queue && queueLoaded && (
        <div className="queue-list">
          {filteredItems.map((item) => (
            <section className="roadmap-card queue-card" key={item.geography_id}>
              <div className="queue-card-head">
                <div>
                  <h2><code>{item.geography_id}</code></h2>
                  <p className="hint">
                    lead {item.lead_score ?? "N/A"} · need {item.need_index ?? "N/A"} · opportunity {item.opportunity_index ?? "N/A"} · {item.approved_count}/4 approved · {item.open_count} open
                  </p>
                </div>
                <div className="queue-card-actions">
                  <span className={`queue-status queue-${item.queue_status}`}>{statusLabel(item.queue_status)}</span>
                  <button type="button" className="link-btn" onClick={() => onOpenLead(item.geography_id)}>Open tract workflow</button>
                </div>
              </div>

              <div className="queue-artifact-list">
                {item.artifact_states
                  .filter((state) => artifactFilter === "all" || state.artifact_type === artifactFilter)
                  .map((state) => (
                    <div className="queue-artifact-row" key={state.artifact_type}>
                      <div className="queue-artifact-state">
                        <strong>{state.artifact_type}</strong>
                        <span className={`review-state review-${state.status}`}>{state.status.replaceAll("_", " ")}</span>
                        <span className="hint">{state.decision_count} decision{state.decision_count === 1 ? "" : "s"}</span>
                      </div>
                      <div className="queue-decision-note">
                        {state.last_decision ? (
                          <>
                            {state.last_decision.notes || state.last_decision.action.replaceAll("_", " ")}
                            <span> — {state.last_decision.actor}, {new Date(state.last_decision.received_at).toLocaleString()}</span>
                          </>
                        ) : "No operator decision yet"}
                      </div>
                      <div className="queue-decision-actions">
                        <button type="button" className="ghost-btn" disabled={busy || !writesEnabled} onClick={() => void decide(item, state.artifact_type, "approved")}>Approve</button>
                        <button type="button" className="ghost-btn" disabled={busy || !writesEnabled || !reviewNotes.trim()} onClick={() => void decide(item, state.artifact_type, "needs_changes")}>Request changes</button>
                        <button type="button" className="ghost-btn" disabled={busy || !writesEnabled || !reviewNotes.trim()} onClick={() => void decide(item, state.artifact_type, "rejected")}>Reject</button>
                      </div>
                    </div>
                  ))}
              </div>
            </section>
          ))}
          {filteredItems.length === 0 && <p className="roadmap-loading">No queue items match the current filters.</p>}
        </div>
      )}

      {queue && <p className="hint queue-boundary">{queue.boundary}</p>}
    </main>
  );
}
