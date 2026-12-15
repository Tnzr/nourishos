import { useState } from "react";
import type { GeographyListItem, LeadsResponse, Summary, TractCollection } from "../api/types";
import { LAYER_GROUP_ORDER, type LayerDef } from "../config";
import PlaceSearch from "./PlaceSearch";
import LeadsPanel from "./LeadsPanel";

interface Props {
  layers: LayerDef[];
  active: LayerDef;
  onActivate: (l: LayerDef) => void;
  summary: Summary | null;
  geographies: GeographyListItem[] | null;
  tracts: TractCollection | null;
  leads: LeadsResponse | null;
  leadsLoading: boolean;
  leadsError: string | null;
  selectedId: string | null;
  onJump: (geoid: string) => void;
}

type Tab = "layers" | "leads";

export default function LayerPanel({
  layers, active, onActivate, summary, geographies, tracts,
  leads, leadsLoading, leadsError, selectedId, onJump,
}: Props) {
  const [tab, setTab] = useState<Tab>(() =>
    new URLSearchParams(window.location.search).get("tab") === "leads" ? "leads" : "layers",
  );
  const [leadsRefreshSignal, setLeadsRefreshSignal] = useState(0);

  const select = (next: Tab) => {
    setTab(next);
    if (next === "leads") setLeadsRefreshSignal((value) => value + 1);
    const url = new URL(window.location.href);
    url.searchParams.set("tab", next);
    window.history.replaceState(null, "", url);
  };

  return (
    <aside className="panel panel-left">
      <div className="panel-tabs" role="tablist">
        <button
          role="tab"
          aria-selected={tab === "layers"}
          className={`tab ${tab === "layers" ? "tab-active" : ""}`}
          onClick={() => select("layers")}
        >
          Map layers
        </button>
        <button
          role="tab"
          aria-selected={tab === "leads"}
          className={`tab ${tab === "leads" ? "tab-active" : ""}`}
          onClick={() => select("leads")}
        >
          Dev leads{leads ? ` · ${leads.leads.length}` : ""}
        </button>
      </div>

      <div hidden={tab !== "leads"}>
        <LeadsPanel
          leads={leads}
          loading={leadsLoading}
          error={leadsError}
          activeId={selectedId}
          refreshSignal={leadsRefreshSignal}
          onJump={onJump}
        />
      </div>
      <div hidden={tab !== "layers"}>
          <section>
            <h2>Derived indicator layers</h2>
            <p className="hint">Tract-level percentiles (0–100) computed within Miami-Dade by scripts/score_indicators.py.</p>
            {LAYER_GROUP_ORDER.map((group) => {
              const groupLayers = layers.filter((l) => l.group === group);
              if (groupLayers.length === 0) return null;
              const hasActive = groupLayers.some((l) => l.column === active.column);
              return (
                <details key={group} className="layer-group" open={group === LAYER_GROUP_ORDER[0] || hasActive}>
                  <summary>{group}</summary>
                  <ul className="layer-list">
                    {groupLayers.map((l) => (
                      <li key={l.column}>
                        <button
                          className={`layer-btn ${active.column === l.column ? "active" : ""}`}
                          onClick={() => onActivate(l)}
                          title={l.blurb}
                        >
                          <span className={`dot ${l.goodHigh ? "dot-good" : "dot-need"}`} />
                          <span className="layer-name">{l.label}</span>
                        </button>
                      </li>
                    ))}
                  </ul>
                </details>
              );
            })}
            <p className="hint blurb">{active.blurb}</p>
          </section>

          <section>
            <h2>Find a place</h2>
            <PlaceSearch tracts={tracts} onPick={onJump} />
          </section>

          <section>
            <h2>County snapshot</h2>
            {summary ? (
              <dl className="stats">
                <div>
                  <dt>Tracts</dt>
                  <dd>{summary.tract_count}</dd>
                </div>
                <div>
                  <dt>Mean Food Sovereignty Score</dt>
                  <dd>{summary.mean_food_sovereignty_score ?? "N/A"}</dd>
                </div>
                <div>
                  <dt>Low-income/low-access tracts (USDA)</dt>
                  <dd>{summary.lila_tracts}</dd>
                </div>
              </dl>
            ) : (
              <p className="hint">…</p>
            )}
            {summary?.top_priority_geographies?.length ? (
              <div className="priority-list">
                <h3>Highest intervention priority</h3>
                <ol>
                  {summary.top_priority_geographies.slice(0, 5).map((g) => (
                    <li key={g.geography_id}>
                      <button className="link-btn" onClick={() => onJump(g.geography_id)}>
                        <code>{g.geography_id}</code> · {g.intervention_priority_score ?? "N/A"}
                      </button>
                    </li>
                  ))}
                </ol>
              </div>
            ) : null}
          </section>

          <section>
            <h2>Jump to tract</h2>
            <select
              className="jump"
              defaultValue=""
              onChange={(e) => {
                if (e.target.value) onJump(e.target.value);
              }}
            >
              <option value="">Select GEOID…</option>
              {(geographies ?? []).map((g) => (
                <option key={g.geography_id} value={g.geography_id}>
                  {g.geography_id} (priority {g.intervention_priority_score ?? "N/A"})
                </option>
              ))}
            </select>
          </section>

          {summary && (
            <section>
              <h2>Sources &amp; vintages</h2>
              <ul className="sources">
                {summary.sources
                  .filter((s) => s.source_id)
                  .map((s) => (
                    <li key={s.source_id}>
                      <strong>{s.source_name ?? s.source_id}</strong>
                      {s.data_vintage && <span className="chip">{s.data_vintage}</span>}
                      {s.publisher && <div className="hint">{s.publisher}</div>}
                    </li>
                  ))}
              </ul>
            </section>
          )}
      </div>
    </aside>
  );
}
