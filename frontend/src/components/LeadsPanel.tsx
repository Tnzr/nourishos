import { useEffect, useMemo, useState } from "react";
import { api, postLeadStatus } from "../api/client";
import type { Lead, LeadsResponse, LeadStatusEvent, LeadStatusId } from "../api/types";
import OutreachPacketView from "./OutreachPacketView";

/**
 * Economic-development lead pipeline.
 *
 * Ranking comes from /api/leads. Status is now append-only server-side workflow
 * state, so operators share the same qualification pipeline instead of keeping
 * browser-local working lists.
 */
const STATUSES: { id: LeadStatusId; label: string }[] = [
  { id: "new", label: "Identified" },
  { id: "researching", label: "Researching" },
  { id: "qualified", label: "Qualified" },
  { id: "contacted", label: "Contacted" },
  { id: "partner_engaged", label: "Partner engaged" },
  { id: "rejected", label: "Rejected" },
];

function csvCell(v: unknown): string {
  const s = v === null || v === undefined ? "" : String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

interface Props {
  leads: LeadsResponse | null;
  loading: boolean;
  error: string | null;
  activeId: string | null;
  refreshSignal: number;
  onJump: (geoid: string) => void;
}

function statusLabel(status: LeadStatusId): string {
  return STATUSES.find((item) => item.id === status)?.label ?? status;
}

export default function LeadsPanel({ leads, loading, error, activeId, refreshSignal, onJump }: Props) {
  const [statusEvents, setStatusEvents] = useState<Record<string, LeadStatusEvent>>({});
  const [openPacket, setOpenPacket] = useState<string | null>(null);
  const [operatorName, setOperatorName] = useState("");
  const [operatorToken, setOperatorToken] = useState("");
  const [statusNote, setStatusNote] = useState("");
  const [statusError, setStatusError] = useState<string | null>(null);
  const [statusBusy, setStatusBusy] = useState(false);
  const [statusesLoaded, setStatusesLoaded] = useState(false);
  const [draftStatuses, setDraftStatuses] = useState<Record<string, LeadStatusId>>({});

  useEffect(() => {
    let cancelled = false;
    setStatusesLoaded(false);
    void api.leadStatuses(operatorToken).then((result) => {
      if (cancelled) return;
      if (result.ok) {
        setStatusEvents(result.value.statuses);
        reconcileDrafts(result.value.statuses);
        setStatusesLoaded(true);
        setStatusError(null);
      } else {
        setStatusesLoaded(false);
        setStatusError(result.error.detail);
      }
    });
    return () => {
      cancelled = true;
    };
  }, [refreshSignal]);

  const statusOf = (geoid: string): LeadStatusId => statusEvents[geoid]?.status ?? "new";

  const counts = useMemo(() => {
    const c = Object.fromEntries(STATUSES.map((status) => [status.id, 0])) as Record<LeadStatusId, number>;
    for (const lead of leads?.leads ?? []) c[statusOf(lead.geography_id)] += 1;
    return c;
  }, [leads, statusEvents]);

  function updateDraftStatus(geoid: string, status: LeadStatusId) {
    setDraftStatuses((prev) => {
      const next = { ...prev };
      if (status === statusOf(geoid)) delete next[geoid];
      else next[geoid] = status;
      return next;
    });
  }

  function reconcileDrafts(statuses: Record<string, LeadStatusEvent>) {
    setDraftStatuses((prev) => Object.fromEntries(
      Object.entries(prev).filter(([geoid, status]) => status !== (statuses[geoid]?.status ?? "new")),
    ));
  }

  async function saveStatus(geoid: string) {
    const status = draftStatuses[geoid] ?? statusOf(geoid);
    if (status === statusOf(geoid)) return;
    setStatusBusy(true);
    setStatusError(null);
    const result = await postLeadStatus(
      geoid,
      { status, actor: operatorName || "local operator", notes: statusNote },
      operatorToken,
    );
    setStatusBusy(false);
    if (result.ok) {
      setStatusEvents(result.value.lead_statuses.statuses);
      setStatusesLoaded(true);
      setDraftStatuses((prev) => {
        const next = { ...prev };
        delete next[geoid];
        return next;
      });
      setStatusNote("");
    } else {
      setStatusError(result.error.detail);
    }
  }

  async function reloadStatuses() {
    setStatusBusy(true);
    setStatusesLoaded(false);
    const result = await api.leadStatuses(operatorToken);
    setStatusBusy(false);
    if (result.ok) {
      setStatusEvents(result.value.statuses);
      reconcileDrafts(result.value.statuses);
      setStatusesLoaded(true);
      setStatusError(null);
    } else {
      setStatusesLoaded(false);
      setStatusError(result.error.detail);
    }
  }

  function exportCsv() {
    const rows = leads?.leads ?? [];
    const header = [
      "rank", "geography_id", "status", "lead_score", "need_index",
      "opportunity_index", "population", "low_income_low_access",
      "median_income", "poverty_rate", "top_driver", "rationale",
    ];
    const body = rows.map((l, i) => [
      i + 1,
      l.geography_id,
      statusLabel(statusOf(l.geography_id)),
      l.lead_score,
      l.need_index,
      l.opportunity_index,
      l.population,
      l.low_income_low_access ? "yes" : "no",
      l.median_income,
      l.poverty_rate,
      l.drivers[0]?.label ?? "",
      l.rationale,
    ]);
    const csv = [header, ...body].map((r) => r.map(csvCell).join(",")).join("\r\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = "nourishos-development-leads.csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="leads">
      <h2>Economic development leads</h2>
      <p className="hint">
        Ranked where unmet need meets production opportunity — a screening list for outreach,
        not an impact forecast.
      </p>

      {loading && <p className="hint">Ranking leads…</p>}
      {error && <p className="api-error inline">{error}</p>}

      {leads && (
        <>
          <div className="pipeline-summary">
            {STATUSES.map((s) => (
              <span key={s.id} className={`pipeline-chip pipeline-${s.id}`}>
                {s.label} <strong>{statusesLoaded ? counts[s.id] : "—"}</strong>
              </span>
            ))}
          </div>

          <details className="operator-access">
            <summary>Operator workflow access</summary>
            <div className="operator-access-grid">
              <label>
                Reviewer
                <input value={operatorName} onChange={(event) => setOperatorName(event.target.value)} placeholder="local operator" maxLength={120} />
              </label>
              <label>
                Operator token
                <input value={operatorToken} onChange={(event) => setOperatorToken(event.target.value)} type="password" placeholder="only if required" autoComplete="off" />
              </label>
              <label>
                Next status note
                <input value={statusNote} onChange={(event) => setStatusNote(event.target.value)} placeholder="optional evidence note" maxLength={1000} />
              </label>
              <button type="button" className="ghost-btn" disabled={statusBusy} onClick={() => void reloadStatuses()}>Reload statuses</button>
            </div>
          </details>
          {statusError && <p className="api-error inline">Lead status store unavailable: {statusError}. Enter a valid operator token and reload before changing or exporting statuses.</p>}
          {!statusesLoaded && !statusError && <p className="hint">Loading shared lead statuses…</p>}

          <button className="ghost-btn" onClick={exportCsv} disabled={leads.leads.length === 0 || !statusesLoaded}>
            Export {leads.leads.length} leads as CSV
          </button>

          <ol className="lead-list">
            {leads.leads.map((lead: Lead, i) => {
              const status = statusOf(lead.geography_id);
              const draftStatus = draftStatuses[lead.geography_id] ?? status;
              const hasPendingDraft = draftStatus !== status;
              const lastEvent = statusEvents[lead.geography_id];
              return (
                <li key={lead.geography_id} className={`lead ${activeId === lead.geography_id ? "lead-active" : ""}`}>
                  <div className="lead-head">
                    <button className="link-btn lead-id" onClick={() => onJump(lead.geography_id)}>
                      <span className="lead-rank">{i + 1}</span>
                      <code>{lead.geography_id}</code>
                    </button>
                    <span className="lead-score" title="Prototype lead score (0–100)">
                      {lead.lead_score}
                    </span>
                  </div>

                  <div className="lead-meta">
                    <span>need {lead.need_index}</span>
                    <span>opportunity {lead.opportunity_index}</span>
                    {lead.population !== null && <span>pop {Math.round(lead.population).toLocaleString()}</span>}
                    {lead.low_income_low_access && <span className="lila-badge">LILA</span>}
                  </div>

                  <div className="lead-drivers">
                    {lead.drivers.map((d) => (
                      <span key={d.label} className="driver-chip">
                        {d.label} {d.value}
                      </span>
                    ))}
                  </div>

                  <div className="lead-actions">
                    <select
                      className={`status-select status-${draftStatus}`}
                      value={draftStatus}
                      disabled={statusBusy || !statusesLoaded}
                      onChange={(event) => updateDraftStatus(lead.geography_id, event.target.value as LeadStatusId)}
                      aria-label={`Outreach status for tract ${lead.geography_id}`}
                    >
                      {STATUSES.map((s) => (
                        <option key={s.id} value={s.id}>{s.label}</option>
                      ))}
                    </select>
                    <button
                      className="link-btn"
                      disabled={statusBusy || !statusesLoaded || !hasPendingDraft}
                      onClick={() => void saveStatus(lead.geography_id)}
                    >
                      Save status
                    </button>
                    <button
                      className="link-btn packet-toggle"
                      onClick={() => setOpenPacket(openPacket === lead.geography_id ? null : lead.geography_id)}
                    >
                      {openPacket === lead.geography_id ? "Hide outreach" : "Outreach packet"}
                    </button>
                  </div>
                  {hasPendingDraft && (
                    <p className="lead-status-note">Pending selection — choose Save status to record it in shared workflow history.</p>
                  )}
                  {lastEvent && (
                    <p className="lead-status-note">
                      {statusLabel(lastEvent.status)} by {lastEvent.actor} · {new Date(lastEvent.received_at).toLocaleString()}
                      {lastEvent.notes ? ` — ${lastEvent.notes}` : ""}
                    </p>
                  )}

                  {openPacket === lead.geography_id && <OutreachPacketView geoid={lead.geography_id} />}
                </li>
              );
            })}
          </ol>

          <p className="hint methodology">{leads.methodology_note}</p>
          <p className="hint">Status changes are append-only workflow events. They do not send outreach, prove partner engagement or record funding commitments automatically.</p>
        </>
      )}
    </div>
  );
}
