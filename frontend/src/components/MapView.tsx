import { useEffect, useRef, useState } from "react";
import maplibregl, { type Map as MLMap, type StyleSpecification, type ExpressionSpecification } from "maplibre-gl";
import workerUrl from "maplibre-gl/dist/maplibre-gl-csp-worker.js?url";
import type { TractCollection } from "../api/types";
import type { LayerDef } from "../config";

const STYLE: StyleSpecification = {
  version: 8,
  sources: {
    basemap: {
      type: "raster",
      tiles: [
        "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
      ],
      tileSize: 256,
      maxzoom: 16,
      attribution: "Tiles © Esri — Source: Esri, HERE, Garmin, NGA, USGS, NPS",
    },
    labels: {
      type: "raster",
      tiles: [
        "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}",
      ],
      tileSize: 256,
      maxzoom: 16,
    },
  },
  layers: [
    { id: "basemap", type: "raster", source: "basemap" },
    { id: "labels", type: "raster", source: "labels" },
  ],
};

function ramp(goodHigh: boolean): [number, string][] {
  const need = [
    [0, "#164e63"],
    [40, "#0891b2"],
    [60, "#f59e0b"],
    [80, "#ef4444"],
    [100, "#fecaca"],
  ] as [number, string][];
  const good = [
    [0, "#7f1d1d"],
    [40, "#ef4444"],
    [60, "#f59e0b"],
    [80, "#22c55e"],
    [100, "#bbf7d0"],
  ] as [number, string][];
  return goodHigh ? good : need;
}

function fillExpr(layer: LayerDef): ExpressionSpecification {
  const stops = ramp(layer.goodHigh).flatMap(([stop, color]) => [stop, color]);
  return [
    "case",
    ["==", ["get", layer.column], null],
    "#334155", // missing data: slate gray, never zero
    ["interpolate", ["linear"], ["get", layer.column], ...stops],
  ] as unknown as ExpressionSpecification;
}

const EMPTY_FILTER = ["==", ["get", "geography_id"], "\u0000"] as unknown as ExpressionSpecification;

interface Hover {
  x: number;
  y: number;
  geoid: string;
  value: number | null;
  accessGap: number | null;
  priority: number | null;
  population: number | null;
}

interface Props {
  tracts: TractCollection | null;
  activeLayer: LayerDef;
  selectedId: string | null;
  onSelect: (geoid: string) => void;
}

maplibregl.setWorkerUrl(workerUrl);

export default function MapView({ tracts, activeLayer, selectedId, onSelect }: Props) {
  const mapRef = useRef<HTMLDivElement>(null);
  const map = useRef<MLMap | null>(null);
  const dataReady = useRef(false);
  const handlersBound = useRef(false);
  const activeLayerRef = useRef(activeLayer);
  activeLayerRef.current = activeLayer;
  const [hover, setHover] = useState<Hover | null>(null);

  useEffect(() => {
    if (map.current || !mapRef.current) return;
    const instance = new maplibregl.Map({
      container: mapRef.current,
      style: STYLE,
      center: [-80.42, 25.72],
      zoom: 9.6,
      attributionControl: false,
    });
    map.current = instance;
    (window as unknown as { __nourishosMap?: MLMap }).__nourishosMap = instance;
    instance.addControl(new maplibregl.NavigationControl({ showCompass: false }), "bottom-right");
    instance.addControl(
      new maplibregl.AttributionControl({ compact: true }),
      "bottom-left",
    );
    instance.on("load", () => {
      dataReady.current = true;
    });
    return () => {
      dataReady.current = false;
      handlersBound.current = false;
      const globalWindow = window as unknown as { __nourishosMap?: MLMap };
      if (globalWindow.__nourishosMap === instance) delete globalWindow.__nourishosMap;
      instance.remove();
      if (map.current === instance) map.current = null;
    };
  }, []);

  useEffect(() => {
    const m = map.current;
    if (!m || !tracts) return;

    const num = (v: unknown): number | null => (typeof v === "number" && Number.isFinite(v) ? v : null);

    const addOrUpdateData = () => {
      const source = m.getSource("tracts") as maplibregl.GeoJSONSource | undefined;
      if (source) {
        source.setData(tracts as unknown as GeoJSON.FeatureCollection);
        return;
      }
      m.addSource("tracts", {
        type: "geojson",
        data: tracts as unknown as GeoJSON.FeatureCollection,
        generateId: true,
      });
      // Appended after the raster reference tiles so indicators sit on top;
      // partial opacity still lets place labels read through.
      m.addLayer({
        id: "tract-fill",
        type: "fill",
        source: "tracts",
        paint: {
          "fill-color": fillExpr(activeLayerRef.current),
          "fill-opacity": 0.72,
        },
      });
      m.addLayer({
        id: "tract-line",
        type: "line",
        source: "tracts",
        paint: { "line-color": "#0f172a", "line-width": 0.6 },
      });
      m.addLayer({
        id: "tract-hover",
        type: "line",
        source: "tracts",
        filter: EMPTY_FILTER,
        paint: { "line-color": "#38bdf8", "line-width": 2 },
      });
      m.addLayer({
        id: "tract-selected",
        type: "line",
        source: "tracts",
        filter: EMPTY_FILTER,
        paint: { "line-color": "#f8fafc", "line-width": 3 },
      });

      if (handlersBound.current) return;
      handlersBound.current = true;

      m.on("click", "tract-fill", (e) => {
        const f = e.features?.[0];
        const gid = f?.properties?.geography_id;
        if (typeof gid === "string") onSelect(gid);
      });
      m.on("mousemove", "tract-fill", (e) => {
        const f = e.features?.[0];
        if (!f) return;
        const p = (f.properties ?? {}) as Record<string, unknown>;
        const gid = p.geography_id;
        if (typeof gid !== "string") return;
        m.getCanvas().style.cursor = "pointer";
        if (m.getLayer("tract-hover")) {
          m.setFilter("tract-hover", ["==", ["get", "geography_id"], gid]);
        }
        setHover({
          x: e.point.x,
          y: e.point.y,
          geoid: gid,
          value: num(p[activeLayerRef.current.column]),
          accessGap: num(p["score_food_access_gap_score"]),
          priority: num(p["score_intervention_priority_score"]),
          population: num(p["population"]),
        });
      });
      m.on("mouseleave", "tract-fill", () => {
        m.getCanvas().style.cursor = "";
        if (m.getLayer("tract-hover")) m.setFilter("tract-hover", EMPTY_FILTER);
        setHover(null);
      });
    };

    if (dataReady.current || m.isStyleLoaded()) addOrUpdateData();
    else m.once("load", addOrUpdateData);
  }, [tracts, activeLayer, onSelect]);

  useEffect(() => {
    const m = map.current;
    if (!m || !m.getLayer("tract-fill")) return;
    m.setPaintProperty("tract-fill", "fill-color", fillExpr(activeLayer));
  }, [activeLayer]);

  useEffect(() => {
    const m = map.current;
    if (!m || !m.getLayer("tract-selected")) return;
    m.setFilter(
      "tract-selected",
      selectedId ? ["==", ["get", "geography_id"], selectedId] : EMPTY_FILTER,
    );
  }, [selectedId, tracts]);

  useEffect(() => {
    const m = map.current;
    if (!m || !selectedId || !m.getLayer("tract-fill")) return;
    const f = tracts?.features.find((ft) => ft.properties.geography_id === selectedId);
    if (!f) return;
    const bounds = new maplibregl.LngLatBounds();
    const geom = f.geometry;
    const rings =
      geom.type === "Polygon" ? geom.coordinates : geom.coordinates.flat();
    for (const ring of rings) for (const [lng, lat] of ring) bounds.extend([lng, lat]);
    if (!bounds.isEmpty()) m.fitBounds(bounds, { padding: 60, maxZoom: 14, duration: 500 });
  }, [selectedId, tracts]);

  const stops = ramp(activeLayer.goodHigh);
  const fmt = (v: number | null) => (v === null ? "N/A" : Math.round(v * 10) / 10);

  return (
    <div className="map-wrap">
      <div ref={mapRef} className="map" />
      {hover && (
        <div className="map-tooltip" style={{ left: hover.x + 14, top: hover.y + 14 }}>
          <div className="tooltip-geoid">
            <code>{hover.geoid}</code>
            {hover.population !== null && (
              <span className="tooltip-pop">pop {Math.round(hover.population).toLocaleString()}</span>
            )}
          </div>
          <div className="tooltip-row tooltip-active">
            <span>{activeLayer.label}</span>
            <strong>{fmt(hover.value)}</strong>
          </div>
          <div className="tooltip-row">
            <span>Food Access Gap</span>
            <strong>{fmt(hover.accessGap)}</strong>
          </div>
          <div className="tooltip-row">
            <span>Intervention Priority</span>
            <strong>{fmt(hover.priority)}</strong>
          </div>
          <div className="tooltip-hint">Click for the full evidence pack</div>
        </div>
      )}
      <div className="legend">
        <div className="legend-title">{activeLayer.label}</div>
        <div className="legend-bar" style={{ background: `linear-gradient(to right, ${stops.map(([v, c]) => `${c} ${(v / 100) * 100}%`).join(", ")})` }} />
        <div className="legend-ends">
          <span>{activeLayer.goodHigh ? "0 lower" : "0"}</span>
          <span className="legend-mid">tract percentile</span>
          <span>{activeLayer.goodHigh ? "100" : "100 higher"}</span>
        </div>
        <div className="legend-missing">
          <span className="swatch swatch-missing" /> missing → shown as N/A, never zero
        </div>
      </div>
      {!tracts && <div className="map-loading">Loading tract geometry…</div>}
    </div>
  );
}
