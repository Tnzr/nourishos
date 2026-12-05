import { useEffect, useRef, useState } from "react";
import type { TractCollection } from "../api/types";

interface Props {
  tracts: TractCollection | null;
  onPick: (geoid: string, label: string) => void;
}

interface Place {
  label: string;
  lat: number;
  lon: number;
}

/** Point-in-polygon (ray casting) against the loaded tract geometry. */
function findTract(tracts: TractCollection, lat: number, lon: number): string | null {
  for (const f of tracts.features) {
    const geom = f.geometry;
    const polys: number[][][][] =
      geom.type === "Polygon" ? [geom.coordinates as number[][][]] : (geom.coordinates as number[][][][]);
    for (const poly of polys) {
      const outer = poly[0];
      let inside = false;
      for (let i = 0, j = outer.length - 1; i < outer.length; j = i++) {
        const [xi, yi] = outer[i];
        const [xj, yj] = outer[j];
        if (yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) inside = !inside;
      }
      if (inside) return String(f.properties.geography_id);
    }
  }
  return null;
}

export default function PlaceSearch({ tracts, onPick }: Props) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Place[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [notFound, setNotFound] = useState(false);
  const boxRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function close(e: MouseEvent) {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) setResults(null);
    }
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);

  async function search(e: React.FormEvent) {
    e.preventDefault();
    const q = query.trim();
    if (!q) return;
    setBusy(true);
    setNotFound(false);
    try {
      const res = await fetch(
        `https://nominatim.openstreetmap.org/search?format=jsonv2&limit=5&q=${encodeURIComponent(q)}`,
      );
      const raw: unknown = await res.json();
      if (!Array.isArray(raw)) throw new Error("bad nominatim payload");
      setResults(
        raw.map((r: Record<string, unknown>) => ({
          label: String(r.display_name ?? ""),
          lat: parseFloat(String(r.lat)),
          lon: parseFloat(String(r.lon)),
        })),
      );
    } catch {
      setResults(null);
      setNotFound(true);
    } finally {
      setBusy(false);
    }
  }

  function pick(p: Place) {
    setResults(null);
    setQuery(p.label.split(",").slice(0, 2).join(", "));
    if (!tracts) {
      setNotFound(true);
      return;
    }
    const geoid = findTract(tracts, p.lat, p.lon);
    if (geoid) onPick(geoid, p.label);
    else setNotFound(true);
  }

  return (
    <div className="place-search" ref={boxRef}>
      <form onSubmit={search}>
        <input
          className="jump"
          type="search"
          placeholder="Search a place — e.g. Little Havana"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          aria-label="Search place"
        />
        <button className="btn-search" type="submit" disabled={busy || !query.trim()}>
          {busy ? "…" : "Find"}
        </button>
      </form>
      {notFound && <p className="hint">No matching Miami-Dade tract found for that place.</p>}
      {results && results.length > 0 && (
        <ul className="place-results">
          {results.map((r, i) => (
            <li key={i}>
              <button className="link-btn" onClick={() => pick(r)} title={r.label}>
                {r.label}
              </button>
            </li>
          ))}
        </ul>
      )}
      {results && results.length === 0 && <p className="hint">No places matched that search.</p>}
    </div>
  );
}
