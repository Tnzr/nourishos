import { useEffect, useState } from "react";
import type { EvidencePack, GeographyListItem, Health, LeadsResponse, Summary, TractCollection } from "./api/types";
import { api, postPlan, type Result } from "./api/client";
import { LAYERS, type LayerDef } from "./config";
import MapView from "./components/MapView";
import LayerPanel from "./components/LayerPanel";
import DetailPanel from "./components/DetailPanel";
import RoadmapPage from "./components/RoadmapPage";
import CommunityIntakePage from "./components/CommunityIntakePage";
import ReviewQueuePage from "./components/ReviewQueuePage";

export default function App() {
  const [health, setHealth] = useState<Health | null>(null);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [tracts, setTracts] = useState<TractCollection | null>(null);
  const [geographies, setGeographies] = useState<GeographyListItem[] | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);
  const [activeLayer, setActiveLayer] = useState<LayerDef>(() => {
    const want = new URLSearchParams(window.location.search).get("layer");
    return LAYERS.find((l) => l.short.toLowerCase().replace(/\s+/g, "-") === want) ?? LAYERS[0];
  });
  const [selectedId, setSelectedId] = useState<string | null>(() => new URLSearchParams(window.location.search).get("geoid"));
  const [pack, setPack] = useState<EvidencePack | null>(null);
  const [packLoading, setPackLoading] = useState(false);
  const [leads, setLeads] = useState<LeadsResponse | null>(null);
  const [leadsLoading, setLeadsLoading] = useState(true);
  const [leadsError, setLeadsError] = useState<string | null>(null);
  const [view, setView] = useState<"map" | "roadmap" | "intake" | "review-queue">(() => {
    const requested = new URLSearchParams(window.location.search).get("view");
    return requested === "roadmap" || requested === "intake" || requested === "review-queue" ? requested : "map";
  });

  const selectView = (next: "map" | "roadmap" | "review-queue") => {
    setView(next);
    const url = new URL(window.location.href);
    if (next === "map") url.searchParams.delete("view");
    else url.searchParams.set("view", next);
    window.history.replaceState(null, "", url);
  };

  const openMap = (geoid: string) => {
    if (geoid) setSelectedId(geoid);
    const url = new URL(window.location.href);
    url.searchParams.delete("view");
    url.searchParams.delete("intake");
    if (geoid) url.searchParams.set("geoid", geoid);
    window.history.replaceState(null, "", url);
    setView("map");
  };

  const openLeadWorkflow = (geoid: string) => {
    openMap(geoid);
    const url = new URL(window.location.href);
    url.searchParams.set("tab", "leads");
    window.history.replaceState(null, "", url);
  };

  useEffect(() => {
    const fromUrl = new URLSearchParams(window.location.search).get("geoid");
    if (fromUrl) setSelectedId(fromUrl);
    void api.health().then(handle);
    void api.summary().then(handle);
    void api.tracts().then(handle);
    void api.geographies().then(handle);

    function handle<T>(r: Result<T>) {
      if (!r.ok) {
        setApiError(`${r.error.tag}: ${"detail" in r.error ? r.error.detail : ""}`);
        return;
      }
      setApiError(null);
      const v = r.value;
      if (Array.isArray(v)) setGeographies(v);
      else if ((v as Health).status) setHealth(v as Health);
      else if ((v as Summary).tract_count !== undefined) setSummary(v as Summary);
      else setTracts(v as TractCollection);
    }
  }, []);

  useEffect(() => {
    void api.leads(12).then((r) => {
      setLeadsLoading(false);
      if (r.ok) {
        setLeads(r.value);
        setLeadsError(null);
      } else {
        setLeadsError(r.error.detail);
      }
    });
  }, []);

  useEffect(() => {
    if (!selectedId) {
      setPack(null);
      return;
    }
    setPackLoading(true);
    void api.evidencePack(selectedId).then((r) => {
      setPackLoading(false);
      if (r.ok) setPack(r.value);
      else setPack(null);
    });
  }, [selectedId]);

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark">◉</span>
          <div>
            <h1>NourishOS</h1>
            <p className="tagline">Food Sovereignty Intelligence · Miami-Dade prototype</p>
          </div>
        </div>
        <div className="topbar-meta">
          <nav className="view-nav" aria-label="Primary views">
            <button type="button" className={view === "map" ? "view-active" : ""} onClick={() => selectView("map")}>Map</button>
            <button type="button" className={view === "roadmap" ? "view-active" : ""} onClick={() => selectView("roadmap")}>Smart roadmap</button>
            <button type="button" className={view === "review-queue" ? "view-active" : ""} onClick={() => selectView("review-queue")}>Review queue</button>
          </nav>
          {health && (
            <span
              className={`mode-badge ${health.mode === "demo" ? "mode-demo" : "mode-live"}`}
              title={health.mode_label}
            >
              {health.mode === "demo" ? "DEMO · bundled extract" : "LIVE · Snowflake"}
            </span>
          )}
          {health && <span className="chip">{health.methodology_version}</span>}
          {health && <span className="chip">{health.tracts} tracts</span>}
        </div>
      </header>

      {apiError && (
        <div className="api-error">
          API unreachable ({apiError}). Start the backend:
          <code>python -m uvicorn backend.main:app --port 8000</code>
        </div>
      )}

      {view === "roadmap" ? (
        <RoadmapPage />
      ) : view === "review-queue" ? (
        <ReviewQueuePage onOpenLead={openLeadWorkflow} />
      ) : view === "intake" ? (
        <CommunityIntakePage geoid={selectedId} onOpenMap={openMap} />
      ) : (
        <div className="columns">
          <LayerPanel
            layers={LAYERS}
            active={activeLayer}
            onActivate={setActiveLayer}
            summary={summary}
            geographies={geographies}
            tracts={tracts}
            leads={leads}
            leadsLoading={leadsLoading}
            leadsError={leadsError}
            selectedId={selectedId}
            onJump={setSelectedId}
          />
          <MapView tracts={tracts} activeLayer={activeLayer} selectedId={selectedId} onSelect={setSelectedId} />
          <DetailPanel
            pack={pack}
            loading={packLoading}
            geoid={selectedId}
            onPlan={postPlan}
          />
        </div>
      )}
    </div>
  );
}
