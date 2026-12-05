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

## 2026-11-16 — Documentation package audit

See `TECHNICAL_AUDIT_REPORT.md` history: `next build` clean (6 routes), `tsc --noEmit` 0 errors,
route sweeps 7/7 local + 6/6 production. (Medi-AI sibling project, kept for provenance.)
