import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { api, postRoadmapActivity } from "../api/client";
import type {
  RoadmapActivityEvent,
  RoadmapEdge,
  RoadmapNode,
  SmartRoadmap,
} from "../api/types";

const HORIZONS = ["0-30 days", "31-90 days", "91-180 days"];
const TRACKS = ["technical", "data", "venture", "social_initiative", "agentic_marketing", "governance"];
const STATUS_ORDER = ["complete", "in_progress", "planned", "blocked"];
const ACTIVITY_TYPES = [
  "note",
  "node_status",
  "lead_qualified",
  "evidence_pack_generated",
  "outreach_drafted",
  "flyer_generated",
  "qr_created",
  "qr_target_tested",
  "form_response_received",
  "forms_verified",
  "petition_reviewed",
  "consent_reviewed",
  "creative_approved",
  "campaign_published",
  "pilot_partner_agreed",
  "contact_directory_verified",
  "approval_console_active",
  "deliverability_configured",
  "audit_logging_enabled",
  "grant_applicant_confirmed",
  "grant_evidence_reviewed",
  "grant_budget_approved",
  "grant_integrity_reviewed",
  "opt_out_channel_active",
];

interface EdgeLine {
  id: string;
  d: string;
  type: string;
  label: string;
}

function fmtTime(ts?: string) {
  if (!ts) return "—";
  const d = new Date(ts);
  return Number.isNaN(d.getTime()) ? ts : d.toLocaleString();
}

function trackLabel(track: string) {
  return track.replace(/_/g, " ");
}

function statusClass(status: string) {
  return `status-${status.replace(/_/g, "-")}`;
}

function FlowGraph({
  nodes,
  edges,
  selectedId,
  onSelect,
}: {
  nodes: RoadmapNode[];
  edges: RoadmapEdge[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const nodeRefs = useRef(new Map<string, HTMLButtonElement>());
  const [lines, setLines] = useState<EdgeLine[]>([]);
  const [size, setSize] = useState({ width: 1, height: 1 });

  const visible = useMemo(() => new Set(nodes.map((n) => n.id)), [nodes]);
  const visibleEdges = useMemo(
    () => edges.filter((e) => visible.has(e.source) && visible.has(e.target)),
    [edges, visible],
  );

  const computeLines = useCallback(() => {
    const container = containerRef.current;
    if (!container) return;
    const bounds = container.getBoundingClientRect();
    setSize({ width: Math.max(1, bounds.width), height: Math.max(1, container.scrollHeight) });
    const next: EdgeLine[] = [];
    for (const edge of visibleEdges) {
      const source = nodeRefs.current.get(edge.source);
      const target = nodeRefs.current.get(edge.target);
      if (!source || !target) continue;
      const a = source.getBoundingClientRect();
      const b = target.getBoundingClientRect();
      const x1 = a.right - bounds.left;
      const y1 = a.top + a.height / 2 - bounds.top;
      const x2 = b.left - bounds.left;
      const y2 = b.top + b.height / 2 - bounds.top;
      const dx = Math.max(42, Math.abs(x2 - x1) / 2);
      const d = `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`;
      next.push({
        id: `${edge.source}-${edge.target}-${edge.type}`,
        d,
        type: edge.type,
        label: `${edge.source} → ${edge.target}: ${edge.label || edge.type}`,
      });
    }
    setLines(next);
  }, [visibleEdges]);

  useLayoutEffect(() => {
    const frame = window.requestAnimationFrame(computeLines);
    const observer = new ResizeObserver(computeLines);
    if (containerRef.current) observer.observe(containerRef.current);
    window.addEventListener("resize", computeLines);
    return () => {
      window.cancelAnimationFrame(frame);
      observer.disconnect();
      window.removeEventListener("resize", computeLines);
    };
  }, [computeLines, nodes]);

  const columns = HORIZONS.map((horizon) => ({
    horizon,
    nodes: nodes.filter((n) => n.horizon === horizon),
  })).filter((col) => col.nodes.length > 0);
  const overflow = nodes.filter((n) => !HORIZONS.includes(n.horizon));
  if (overflow.length) columns.push({ horizon: "Later / unscheduled", nodes: overflow });

  return (
    <div className="flow-shell" ref={containerRef}>
      <svg className="flow-edges" width={size.width} height={size.height} aria-hidden="true">
        <defs>
          <marker id="edge-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="strokeWidth">
            <path d="M 0 0 L 8 4 L 0 8 z" fill="#64748b" />
          </marker>
        </defs>
        {lines.map((line) => (
          <path key={line.id} className={`flow-edge edge-${line.type}`} d={line.d} markerEnd="url(#edge-arrow)">
            <title>{line.label}</title>
          </path>
        ))}
      </svg>
      <div className="flow-columns">
        {columns.map((col) => (
          <section className="flow-column" key={col.horizon}>
            <header>
              <span>{col.horizon}</span>
              <strong>{col.nodes.length}</strong>
            </header>
            <div className="flow-node-list">
              {col.nodes.map((node) => (
                <button
                  type="button"
                  key={node.id}
                  ref={(el) => {
                    if (el) nodeRefs.current.set(node.id, el);
                    else nodeRefs.current.delete(node.id);
                  }}
                  className={`roadmap-node ${selectedId === node.id ? "node-selected" : ""}`}
                  onClick={() => onSelect(node.id)}
                >
                  <span className="node-kicker">
                    <span className="kind-chip">{node.kind}</span>
                    <span className={`status-pill ${statusClass(node.effective_status)}`}>{node.effective_status.replace(/_/g, " ")}</span>
                  </span>
                  <strong>{node.title}</strong>
                  <span className="node-track">{trackLabel(node.track)} · {node.owner}</span>
                  <span className="progress-line">
                    <span className="progress-track"><span style={{ width: `${node.effective_scaffold_pct}%` }} /></span>
                    <span>{node.effective_scaffold_pct}% scaffold</span>
                  </span>
                  <span className="node-exit">exit {node.effective_exit_status.replace(/_/g, " ")}</span>
                </button>
              ))}
            </div>
          </section>
        ))}
      </div>
      <div className="edge-legend">
        {["depends_on", "informs", "produces", "validates", "blocks"].map((type) => (
          <span key={type}><i className={`legend-edge edge-${type}`} />{type.replace(/_/g, " ")}</span>
        ))}
      </div>
    </div>
  );
}

function NodeInspector({ node, edges, onSelect }: { node: RoadmapNode | null; edges: RoadmapEdge[]; onSelect: (id: string) => void }) {
  if (!node) {
    return (
      <section className="roadmap-card inspector empty-inspector">
        <h2>Node inspector</h2>
        <p className="hint">Select a roadmap node to inspect methodology, evidence, dependencies and live operational activity.</p>
      </section>
    );
  }
  const inbound = edges.filter((e) => e.target === node.id);
  const outbound = edges.filter((e) => e.source === node.id);
  const evidenceUrl = (url?: string) => {
    if (!url) return null;
    if (/^https?:\/\//.test(url)) return url;
    return `https://github.com/Tnzr/nourishos/blob/main/${url.replace(/^\.\//, "")}`;
  };
  return (
    <section className="roadmap-card inspector">
      <div className="inspector-head">
        <div>
          <h2>{node.title}</h2>
          <p className="hint"><code>{node.id}</code> · {node.kind} · {trackLabel(node.track)}</p>
        </div>
        <span className={`status-pill ${statusClass(node.effective_status)}`}>{node.effective_status.replace(/_/g, " ")}</span>
      </div>
      <div className="metric-strip">
        <div><span>Scaffold</span><strong>{node.effective_scaffold_pct}%</strong></div>
        <div><span>Exit validation</span><strong>{node.effective_exit_status.replace(/_/g, " ")}</strong></div>
        <div><span>Progress source</span><strong>{node.progress_source === "activity_overlay" ? "live activity" : "canonical YAML"}</strong></div>
      </div>
      <p className="methodology">{node.methodology}</p>

      <h3>Evidence</h3>
      <ul className="evidence-list">
        {node.evidence.map((ev, idx) => {
          const href = evidenceUrl(ev.url);
          return (
            <li key={`${ev.label}-${idx}`}>
              <span className={`evidence-label evidence-${ev.label.toLowerCase()}`}>{ev.label}</span>
              <div>
                <p>{ev.text}</p>
                {href && <a href={href} target="_blank" rel="noreferrer">Open evidence</a>}
                {ev.local_exists === false && <span className="missing-evidence">local artifact missing</span>}
                {ev.local_exists === true && <span className="present-evidence">local artifact present</span>}
              </div>
            </li>
          );
        })}
      </ul>

      <h3>Exit criteria</h3>
      <ul className="exit-list">
        {node.exit_criteria.map((item) => <li key={item}>{item}</li>)}
      </ul>

      <h3>Dependencies</h3>
      <div className="dependency-list">
        <div>
          <span className="hint">Receives from</span>
          {inbound.length ? inbound.map((edge) => (
            <button type="button" key={`in-${edge.source}`} className="link-btn" onClick={() => onSelect(edge.source)}>
              {edge.source} <em>{edge.type.replace(/_/g, " ")}</em>
            </button>
          )) : <p className="hint">No inbound dependencies.</p>}
        </div>
        <div>
          <span className="hint">Feeds into</span>
          {outbound.length ? outbound.map((edge) => (
            <button type="button" key={`out-${edge.target}`} className="link-btn" onClick={() => onSelect(edge.target)}>
              {edge.target} <em>{edge.type.replace(/_/g, " ")}</em>
            </button>
          )) : <p className="hint">No outbound dependencies.</p>}
        </div>
      </div>

      {node.last_activity && (
        <div className="last-activity">
          <h3>Latest activity</h3>
          <p><strong>{node.last_activity.type}</strong> by {node.last_activity.actor} · {fmtTime(node.last_activity.ts)}</p>
          <p className="hint">{node.last_activity.text}</p>
        </div>
      )}
    </section>
  );
}

function GatesPanel({ data }: { data: SmartRoadmap }) {
  return (
    <section className="roadmap-card">
      <h2>Readiness gates</h2>
      <div className="gate-list">
        {data.readiness_gates.map((gate) => (
          <details key={gate.id} className={`gate gate-${gate.status}`}>
            <summary>
              <span>{gate.id.replace(/-/g, " ")}</span>
              <strong>{gate.status} · {gate.met_count}/{gate.total_count}</strong>
            </summary>
            <ul>
              {gate.required_evidence.map((check) => (
                <li key={check.text} className={check.met ? "check-met" : "check-missing"}>
                  <span>{check.met ? "✓" : "○"}</span>
                  <div><strong>{check.text}</strong><p>{check.rationale}</p></div>
                </li>
              ))}
            </ul>
          </details>
        ))}
      </div>
    </section>
  );
}

function SentinelPanel({ data }: { data: SmartRoadmap }) {
  const findings = data.sentinel.findings;
  return (
    <section className="roadmap-card">
      <div className="panel-head-row">
        <h2>Sentinel</h2>
        <span className="chip">read-only</span>
      </div>
      <div className="sentinel-counts">
        <span className="sentinel-critical">{data.sentinel.counts.critical ?? 0} critical</span>
        <span className="sentinel-warning">{data.sentinel.counts.warning ?? 0} warnings</span>
        <span>{data.sentinel.counts.info ?? 0} info</span>
      </div>
      {findings.length === 0 ? <p className="hint">No consistency findings.</p> : (
        <ul className="sentinel-list">
          {findings.slice(0, 8).map((finding, idx) => (
            <li key={`${finding.code}-${idx}`} className={`finding-${finding.severity}`}>
              <strong>{finding.severity}</strong>
              <div>
                <p>{finding.message}</p>
                {finding.recommendation && <span>{finding.recommendation}</span>}
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function ActivityComposer({ data, selectedNode, onPosted }: { data: SmartRoadmap; selectedNode: RoadmapNode | null; onPosted: () => void }) {
  const [type, setType] = useState("note");
  const [node, setNode] = useState(selectedNode?.id ?? "");
  const [actor, setActor] = useState("operator");
  const [operatorToken, setOperatorToken] = useState("");
  const [text, setText] = useState("");
  const [status, setStatus] = useState("");
  const [exitStatus, setExitStatus] = useState("");
  const [scaffold, setScaffold] = useState("");
  const [evidenceText, setEvidenceText] = useState("");
  const [evidenceUrl, setEvidenceUrl] = useState("");
  const [detailsJson, setDetailsJson] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const canWrite = data.activity.persistence.write_enabled;

  const selectedNodeId = selectedNode?.id ?? "";
  useEffect(() => {
    if (selectedNodeId) setNode(selectedNodeId);
  }, [selectedNodeId]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    setMessage(null);
    let details: Record<string, unknown> = {};
    if (type === "node_status") {
      if (status) details.status = status;
      if (exitStatus) details.exit_status = exitStatus;
      if (scaffold.trim()) details.scaffold_pct = Number(scaffold);
      if (evidenceText.trim()) details.evidence_text = evidenceText.trim();
      if (evidenceUrl.trim()) details.evidence_url = evidenceUrl.trim();
    } else if (detailsJson.trim()) {
      try {
        const parsed: unknown = JSON.parse(detailsJson);
        if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) throw new Error("details must be a JSON object");
        details = parsed as Record<string, unknown>;
      } catch (err) {
        setBusy(false);
        setError(err instanceof Error ? err.message : String(err));
        return;
      }
    }
    const result = await postRoadmapActivity({ type, node, actor, text, details }, operatorToken);
    setBusy(false);
    if (!result.ok) {
      setError(result.error.detail);
      return;
    }
    setMessage(`Logged ${result.value.event.type} at ${fmtTime(result.value.event.ts)}`);
    setText("");
    setDetailsJson("");
    onPosted();
  };

  return (
    <section className="roadmap-card activity-composer">
      <div className="panel-head-row">
        <h2>Log agentic activity</h2>
        <span className={`chip ${canWrite ? "write-on" : "write-off"}`}>{canWrite ? "writes enabled" : "read-only"}</span>
      </div>
      <p className="hint">Operational progress only. External outreach, publication, petitions and commitments still require human approval.</p>
      <form onSubmit={submit}>
        <label>Type
          <select value={type} onChange={(e) => setType(e.target.value)}>
            {ACTIVITY_TYPES.map((item) => <option key={item} value={item}>{item.replace(/_/g, " ")}</option>)}
          </select>
        </label>
        <label>Roadmap node
          <select value={node} onChange={(e) => setNode(e.target.value)}>
            <option value="">General / no node</option>
            {data.nodes.map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}
          </select>
        </label>
        <label>Actor
          <input value={actor} onChange={(e) => setActor(e.target.value)} maxLength={120} required />
        </label>
        <label>Operator token
          <input type="password" value={operatorToken} onChange={(e) => setOperatorToken(e.target.value)} autoComplete="off" placeholder="required for status/approval events" />
        </label>
        <label className="wide">Activity note
          <textarea value={text} onChange={(e) => setText(e.target.value)} maxLength={1000} rows={3} placeholder="What changed, what evidence was produced, and what needs review?" required />
        </label>
        {type === "node_status" ? (
          <div className="status-grid wide">
            <label>Status
              <select value={status} onChange={(e) => setStatus(e.target.value)}>
                <option value="">No change</option>
                {STATUS_ORDER.map((item) => <option key={item} value={item}>{item.replace(/_/g, " ")}</option>)}
              </select>
            </label>
            <label>Scaffold %
              <input type="number" min="0" max="100" value={scaffold} onChange={(e) => setScaffold(e.target.value)} placeholder="0–100" />
            </label>
            <label>Exit status
              <select value={exitStatus} onChange={(e) => setExitStatus(e.target.value)}>
                <option value="">No change</option>
                {["validated", "in_progress", "not_started", "blocked"].map((item) => <option key={item} value={item}>{item.replace(/_/g, " ")}</option>)}
              </select>
            </label>
            <label>Evidence note
              <input value={evidenceText} onChange={(e) => setEvidenceText(e.target.value)} placeholder="Measured evidence summary" />
            </label>
            <label>Evidence URL/path
              <input value={evidenceUrl} onChange={(e) => setEvidenceUrl(e.target.value)} placeholder="docs/... or https://..." />
            </label>
          </div>
        ) : (
          <label className="wide">Optional metadata JSON
            <textarea value={detailsJson} onChange={(e) => setDetailsJson(e.target.value)} rows={2} placeholder='{"artifact":"docs/example.md","review_state":"draft"}' />
          </label>
        )}
        <button className="primary wide" type="submit" disabled={busy || !canWrite}>{busy ? "Logging…" : "Append activity"}</button>
      </form>
      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}
    </section>
  );
}

function ActivityFeed({ events, onSelectNode }: { events: RoadmapActivityEvent[]; onSelectNode: (id: string) => void }) {
  return (
    <section className="roadmap-card activity-feed">
      <h2>Recent activity</h2>
      {events.length === 0 ? <p className="hint">No operational activity yet. Use the composer or have an agent append a typed event.</p> : (
        <ol>
          {events.slice(0, 12).map((event) => (
            <li key={event.id}>
              <div className="activity-head">
                <span className="activity-type">{event.type.replace(/_/g, " ")}</span>
                <time>{fmtTime(event.ts)}</time>
              </div>
              <p>{event.text}</p>
              <div className="activity-meta">
                <span>{event.actor}</span>
                {event.node && <button type="button" className="link-btn" onClick={() => onSelectNode(event.node)}>{event.node}</button>}
              </div>
              {Object.keys(event.details || {}).length > 0 && (
                <details className="activity-details">
                  <summary>metadata</summary>
                  <pre>{JSON.stringify(event.details, null, 2)}</pre>
                </details>
              )}
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}

export default function RoadmapPage() {
  const [data, setData] = useState<SmartRoadmap | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedId, setSelectedId] = useState<string | null>(() => new URLSearchParams(window.location.search).get("node"));
  const [track, setTrack] = useState("all");
  const [status, setStatus] = useState("all");
  const [query, setQuery] = useState("");

  const load = useCallback(async (silent = false) => {
    if (!silent) setLoading(true);
    const result = await api.roadmap();
    if (result.ok) {
      setData(result.value);
      setError(null);
    } else {
      setError(result.error.detail);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    void load();
    const timer = window.setInterval(() => void load(true), 15000);
    return () => window.clearInterval(timer);
  }, [load]);

  useEffect(() => {
    const url = new URL(window.location.href);
    if (selectedId) url.searchParams.set("node", selectedId);
    else url.searchParams.delete("node");
    window.history.replaceState(null, "", url);
  }, [selectedId]);

  const filteredNodes = useMemo(() => {
    if (!data) return [];
    const needle = query.trim().toLowerCase();
    return data.nodes.filter((node) => {
      if (track !== "all" && node.track !== track) return false;
      if (status !== "all" && node.effective_status !== status) return false;
      if (needle && ![node.title, node.id, node.owner, node.methodology].join(" ").toLowerCase().includes(needle)) return false;
      return true;
    });
  }, [data, track, status, query]);

  const selectedNode = data?.nodes.find((n) => n.id === selectedId) ?? null;
  const stats = useMemo(() => {
    if (!data) return null;
    const avg = Math.round(data.nodes.reduce((sum, n) => sum + n.effective_scaffold_pct, 0) / Math.max(1, data.nodes.length));
    const counts = Object.fromEntries(STATUS_ORDER.map((s) => [s, data.nodes.filter((n) => n.effective_status === s).length]));
    const gatesReady = data.readiness_gates.filter((g) => g.status === "ready").length;
    return { avg, counts, gatesReady };
  }, [data]);

  if (loading && !data) {
    return <main className="roadmap-page"><div className="roadmap-loading">Loading smart roadmap…</div></main>;
  }
  if (!data) {
    return <main className="roadmap-page"><div className="api-error inline">Roadmap API unavailable: {error}</div></main>;
  }

  return (
    <main className="roadmap-page">
      <header className="roadmap-hero">
        <div>
          <p className="eyebrow">Smart agentic roadmap</p>
          <h1>{data.topic}</h1>
          <p>Canonical structure from <code>{data.canonical_source}</code>; live state overlays arrive through append-only operational activity. Scaffold progress is not real-world exit validation.</p>
        </div>
        <div className="hero-meta">
          <span className="chip">{data.schema_version}</span>
          <span className="chip">{data.data_mode} data mode</span>
          <span className="chip">updated {fmtTime(data.generated_at)}</span>
          <button type="button" className="ghost-btn hero-refresh" onClick={() => void load()}>Refresh</button>
        </div>
      </header>

      {error && <div className="api-error inline">Refresh failed: {error}</div>}

      {stats && (
        <section className="roadmap-kpis">
          <div><span>Average scaffold</span><strong>{stats.avg}%</strong></div>
          <div><span>In progress</span><strong>{stats.counts.in_progress}</strong></div>
          <div><span>Planned</span><strong>{stats.counts.planned}</strong></div>
          <div><span>Blocked</span><strong>{stats.counts.blocked}</strong></div>
          <div><span>Gates ready</span><strong>{stats.gatesReady}/{data.readiness_gates.length}</strong></div>
          <div><span>Activity events</span><strong>{data.activity.count}</strong></div>
        </section>
      )}

      <section className="roadmap-controls">
        <label>Track
          <select value={track} onChange={(e) => setTrack(e.target.value)}>
            <option value="all">All tracks</option>
            {TRACKS.map((item) => <option key={item} value={item}>{trackLabel(item)}</option>)}
          </select>
        </label>
        <label>Status
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="all">All statuses</option>
            {STATUS_ORDER.map((item) => <option key={item} value={item}>{item.replace(/_/g, " ")}</option>)}
          </select>
        </label>
        <label className="roadmap-search">Search
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="node, owner, method…" />
        </label>
        <span className="chip persistence-chip">{data.activity.persistence.label}</span>
      </section>

      <div className="roadmap-layout">
        <section className="flow-panel">
          <div className="panel-head-row">
            <h2>Dependency flow</h2>
            <span className="hint">arrows point prerequisite → dependent</span>
          </div>
          {filteredNodes.length ? (
            <FlowGraph nodes={filteredNodes} edges={data.edges} selectedId={selectedId} onSelect={setSelectedId} />
          ) : <p className="hint">No nodes match the current filters.</p>}
        </section>

        <aside className="roadmap-side">
          <NodeInspector node={selectedNode} edges={data.edges} onSelect={setSelectedId} />
          <GatesPanel data={data} />
          <SentinelPanel data={data} />
          <ActivityComposer data={data} selectedNode={selectedNode} onPosted={() => void load(true)} />
          <ActivityFeed events={data.activity.events} onSelectNode={setSelectedId} />
        </aside>
      </div>
    </main>
  );
}
