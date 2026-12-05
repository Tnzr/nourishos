# Validation Log — NourishOS

Hackathon validation evidence. Newest first. Every claim lists how it was checked.

## 2026-12-05 — React/FastAPI vertical slice (feat/p0-mvp)

**Verified (commands + outputs observed):**

- `python -m pytest tests -q` → **22 passed** (scoring 8, evidence/planner 5, backend API 9,
  incl. demo-mode labeling, GEOID string preservation, N/A-not-zero policy,
  `template_fallback` provenance, no unsourced numbers in plans).
- `cd frontend && npm run build` → **tsc strict + vite build OK**
  (`dist/index.html` 0.43 kB, JS 963.84 kB / gzip 270 kB). Static-buildable, host-ready.
- Backend endpoints over HTTP (localhost:8000, observed 200s):
  - `/api/health` → mode `demo`, label contains "not a live Snowflake session", 706 tracts, 7 layers.
  - `/api/summary` → 706 tracts, mean Food Sovereignty 50.1, **28 LILA tracts** (real USDA flags),
    top-10 priority geographies, 5 source-registry entries + 1 documented gap.
  - `/api/geojson` → FeatureCollection, properties flattened for MapLibre
    (`score_*` at top level), GEOIDs as strings.
  - `/api/geography/12086011408` → evidence pack `nourishos.evidence.v1`:
    original PLACES/SRAM/NRI values beside normalized scores, 6 missing fields as
    N/A entries (ACS gap), completeness 62.5%, methodology weights, 3 caveats.
  - `POST /api/plan` (12086011408, city_county, en) → 200; `meta.provider =
    "template_fallback"`; plan text states it is not Gemma output; numbers are
    evidence-bound (test-enforced).
- Data pipeline re-run after SRAM column correction:
  `low_income_low_access_flag` = real USDA LILA flag (28 tracts);
  `low_access_population` = real counts (0–9,026); `low_income_low_access_share`
  = low-income share (0–107.6%, SRAM methodology permits >100%).

**Known gaps (documented, not hidden):**

- Census ACS requires an API key → income/poverty/vehicle fields null (N/A in UI,
  never zero). Set `CENSUS_API_KEY` and re-run ingest to fill.
- Affordability Need + Production Opportunity layers are N/A for most tracts
  (they depended on ACS fields + land-use proxies); map renders them gray.
- In-browser UI load could not be confirmed in the headless verification browser
  (text snapshots showed the shell but not updated data states); API contract is
  fully test-verified. Screenshots under `assets/screenshots/` were **not**
  captured this session — capture manually per `docs/specs/demo-video.md`.

**Demo-mode honesty:** the UI header and `/api/health` both say
"DEMO — bundled public-data extract (not a live Snowflake session)". No claim of
a live Snowflake session is made anywhere. Gemma is not configured; all plans
are `template_fallback` and labeled as such.

## 2026-12-05 — Map UX fixes (post-P0)

- **Basemap provider switched to Esri (no key):** the initial fix kept Carto
  (`dark_all/{z}/{x}/{y}@2x.png`), but the user still saw Carto's "API Key
  required" placeholder (stale cached bundle in their tab, plus Carto's
  tightening key policy). The app now uses Esri's key-free raster canvases:
  `Canvas/World_Dark_Gray_Base` + `World_Dark_Gray_Reference` (place labels),
  `{z}/{y}/{x}` order per ArcGIS REST convention. Tile endpoint verified HTTP
  200 `image/jpeg` (z10 Miami tile). Carto is fully removed from the bundle.
- **Gzip:** `GZipMiddleware` added to the backend; `/api/geojson` (1.6 MB
  plain) now ships compressed, so first paint with tracts is much faster.
- **Basemap watermark fixed:** the Carto tile URLs lacked `{z}/{x}/{y}` (every
  tile rendered Carto's "API Key required" image). Now
  `https://{a,b,c}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}@2x.png` — key-free,
  attribution shown on-map. Verified: screenshot shows dark basemap + attribution,
  no watermark.
- **Natural-name place search added** (`frontend/src/components/PlaceSearch.tsx`):
  type "Little Havana", get Nominatim (OSM, key-free) matches, resolve to the
  containing tract by point-in-polygon, select it. Falls back to an explicit
  "no matching tract" message. No API key required.
- **Hierarchical layer grouping:** the 7 layers are grouped into collapsible
  sections — "Need & access", "Opportunity & risk", "Composite scores"
  (`frontend/src/config.ts` LAYER_GROUP_ORDER).
- **Hosting updated:** FastAPI mounts `frontend/dist` as static files
  (`html=True`) — one process at `127.0.0.1:8000` serves UI + API same-origin.
  Verified over HTTP (200 HTML) and via in-browser synchronous-XHR probe
  (health 408B / geojson 1.6MB / summary 3.7KB, all HTTP 200); probe files removed.
- Planner title falls back to GEOID when the tract name is empty (previously
  rendered "Plan — " with a dangling dash).
- `npm run build` passes strict TS after these changes; `pytest tests -q` → 22 passed.

**Note on verification tooling:** Mel's headless browser captures at t≈0, so its
screenshots show the pre-data shell ("Loading tract geometry…"); the server
access log plus the sync-XHR probe prove the same page load fetches all four
API resources with HTTP 200. Screenshots in `assets/screenshots/` are therefore
shell-only; a human capture in a real browser is the better demo artifact.

## 2026-12-05 — Data pipeline repair + interactive map + development leads

**Root cause of the "mostly gray map" the user reported:** the TIGER ingest
writer emitted Polygon coordinates as a bare ring (`[[x,y],…]`) instead of the
GeoJSON-required `[ring]` (`[[[x,y],…]]`). MapLibre silently drops malformed
geometry, so 702 of 706 tracts never rendered — the handful of visible ones
were the 4 that happened to be wrapped correctly. Fixed in
`scripts/ingest_public_data.py` (MultiPolygon wrapping too) and the bundled
`data/sample/tract_geometry.geojson` was repaired in place. Regression test
`test_geojson_geometry_is_valid_nested_rings` fails on the old output.

**Two more data bugs found while investigating:**
- `score_production_opportunity_score` was null for every tract: population has
  `direction: "context"` and `score_rows` skipped percentile computation for
  context indicators, so its only input was always missing. Percentiles are now
  computed for every indicator.
- `poverty_rate`, `no_vehicle_rate`, `no_internet_rate` were never derived —
  the ingest stored raw counts only. `_finish_acs()` now derives the rates, and
  `B28002_002E` (households *with* internet) was corrected to `B28002_013E`
  (no internet subscription).

**ACS without an API key:** `api.census.gov` now returns a "Missing Key" HTML
page (HTTP 200) for keyless requests. The ingest therefore falls back to the
key-free Census Reporter mirror (`api.censusreporter.org`, same ACS 5-year
tables) when `CENSUS_API_KEY` is unset. Real data merged for 706/706 tracts:
median income 690, poverty rate 698, no-vehicle rate 698, no-internet 698.
Both `Affordability Need` and `Production Opportunity` layers now have data
(previously 0/706 — those two of seven layers rendered entirely gray).

**Interactivity:** hover tooltip (GEOID, population, active layer value, access
gap, intervention priority), hover outline, persistent selection outline,
click-to-select, `?geoid=` and `?tab=leads` deep links.

**Economic-development leads:** `/api/leads` ranks tracts where unmet need
meets production opportunity —
`0.55 × mean(access gap, affordability, health burden) + 0.45 × production
opportunity`, with per-lead drivers and rationale. The left panel's "Dev leads"
tab lists them with LILA badges and a local outreach pipeline
(Identified → Contacted → Engaged → Committed → Declined) persisted in
localStorage, plus CSV export for handing to the council. Labeled as a
screening heuristic, not an impact forecast.

**Verification (this round):** `pytest tests -q` → 25 passed (new geometry,
leads-ranking and leads-LILA tests); `npm run build` → strict TS + Vite green;
`/api/leads` returns 706 ranked leads with the top score recomputable from its
published components; `/api/geojson` carries all 7 score columns. Rendered
proof captured with Chrome headless + `--virtual-time-budget=15000`
(`assets/screenshots/leads_verified.png`, `leads_tab_verified.png`): all 706
tracts choropleth-colored over the Esri basemap, county snapshot populated
(706 tracts, mean FS 50, 28 LILA), leads list populated.

## 2026-11-16 — Documentation package audit

See `TECHNICAL_AUDIT_REPORT.md` history: `next build` clean (6 routes), `tsc --noEmit` 0 errors,
route sweeps 7/7 local + 6/6 production. (Medi-AI sibling project, kept for provenance.)
