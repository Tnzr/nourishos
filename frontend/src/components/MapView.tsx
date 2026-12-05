import { useEffect, useRef } from "react";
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

  useEffect(() => {
    if (map.current || !mapRef.current) return;
    map.current = new maplibregl.Map({
      container: mapRef.current,
      style: STYLE,
      center: [-80.42, 25.72],
      zoom: 9.6,
      attributionControl: false,
    });
    (window as unknown as { __nourishosMap?: MLMap }).__nourishosMap = map.current;
    map.current.addControl(new maplibregl.NavigationControl({ showCompass: false }), "bottom-right");
    map.current.addControl(
      new maplibregl.AttributionControl({ compact: true }),
      "bottom-left",
    );
    map.current.on("load", () => {
      dataReady.current = true;
      tryAdd();
    });

    function tryAdd() {
      const m = map.current;
      if (!m || !dataReady.current) return;
      // data may still be loading; the [tracts] effect retries via setData
    }
  }, []);

  useEffect(() => {
    const m = map.current;
    if (!m || !tracts) return;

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
      // Append after the raster reference tiles so the indicator visualization
      // is visibly on top; partial opacity still reveals place labels beneath.
      m.addLayer({
        id: "tract-fill",
        type: "fill",
        source: "tracts",
        paint: {
          "fill-color": fillExpr(activeLayer),
          "fill-opacity": 0.72,
        },
      });
      m.addLayer({
        id: "tract-line",
        type: "line",
        source: "tracts",
        paint: { "line-color": "#0f172a", "line-width": 0.6 },
      });
      m.on("click", "tract-fill", (e) => {
        const f = e.features?.[0];
        const gid = f?.properties?.geography_id;
        if (typeof gid === "string") onSelect(gid);
      });
      m.on("mouseenter", "tract-fill", () => {
        m.getCanvas().style.cursor = "pointer";
      });
      m.on("mouseleave", "tract-fill", () => {
        m.getCanvas().style.cursor = "";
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

  return (
    <div className="map-wrap">
      <div ref={mapRef} className="map" />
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
