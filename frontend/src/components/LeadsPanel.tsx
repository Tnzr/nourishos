import { useEffect, useMemo, useState } from "react";
import type { Lead, LeadsResponse } from "../api/types";
import OutreachPacketView from "./OutreachPacketView";

/**
 * Economic-development lead pipeline.
 *
 * The ranking comes from /api/leads (prototype screening heuristic). The
 * outreach status is a local, per-browser working list — this prototype has no
 * server-side CRM, so statuses live in localStorage and export to CSV for
 * handing to the council.
 */
export type LeadStatus = "new" | "contacted" | "engaged" | "committed" | "declined";

const STATUSES: { id: LeadStatus; label: string }[] = [
  { id: "new", label: "Identified" },
  { id: "contacted", label: "Contacted" },
  { id: "engaged", label: "Engaged" },
  { id: "committed", label: "Committed" },
  { id: "declined", label: "Declined" },
];

const STORE_KEY = "nourishos.leadStatus.v1";

function readStatuses(): Record<string, LeadStatus> {
  try {
    const raw = JSON.parse(localStorage.getItem(STORE_KEY) ?? "{}") as unknown;
    return typeof raw === "object" && raw !== null ? (raw as Record<string, LeadStatus>) : {};
  } catch {
    return {};
  }
}

function csvCell(v: unknown): string {
  const s = v === null || v === undefined ? "" : String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

interface Props {
  leads: LeadsResponse | null;
  loading: boolean;
  error: string | null;
  activeId: string | null;
  onJump: (geoid: string) => void;
}

export default function LeadsPanel({ leads, loading, error, activeId, onJump }: Props) {
  const [statuses, setStatuses] = useState<Record<string, LeadStatus>>(() => readStatuses());
  const [openPacket, setOpenPacket] = useState<string | null>(null);

  useEffect(() => {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(statuses));
    } catch {
      /* private mode: pipeline is simply not persisted */
    }
  }, [statuses]);

  const counts = useMemo(() => {
    const c: Record<LeadStatus, number> = {
      new: 0, contacted: 0, engaged: 0, committed: 0, declined: 0,
    };
    for (const lead of leads?.leads ?? []) c[statuses[lead.geography_id] ?? "new"] += 1;
    return c;
  }, [leads, statuses]);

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
      STATUSES.find((s) => s.id === (statuses[l.geography_id] ?? "new"))?.label ?? "Identified",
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
                {s.label} <strong>{counts[s.id]}</strong>
              </span>
            ))}
          </div>

          <button className="ghost-btn" onClick={exportCsv} disabled={leads.leads.length === 0}>
            Export {leads.leads.length} leads as CSV
          </button>

          <ol className="lead-list">
            {leads.leads.map((lead: Lead, i) => {
              const status = statuses[lead.geography_id] ?? "new";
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
                      className={`status-select status-${status}`}
                      value={status}
                      onChange={(e) =>
                        setStatuses((prev) => ({ ...prev, [lead.geography_id]: e.target.value as LeadStatus }))
                      }
                      aria-label={`Outreach status for tract ${lead.geography_id}`}
                    >
                      {STATUSES.map((s) => (
                        <option key={s.id} value={s.id}>{s.label}</option>
                      ))}
                    </select>
                    <button
                      className="link-btn packet-toggle"
                      onClick={() => setOpenPacket(openPacket === lead.geography_id ? null : lead.geography_id)}
                    >
                      {openPacket === lead.geography_id ? "Hide outreach" : "Outreach packet"}
                    </button>
                  </div>

                  {openPacket === lead.geography_id && <OutreachPacketView geoid={lead.geography_id} />}
                </li>
              );
            })}
          </ol>

          <p className="hint methodology">{leads.methodology_note}</p>
        </>
      )}
    </div>
  );
}
