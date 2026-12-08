# Integration Log

Implementation decisions and cross-agent integration points. Newest first.

## 2026-12-08 — Interactive smart agentic roadmap integration

**Created/integrated:**

- `app/services/roadmap.py` — canonical YAML loader, evidence-state computation, activity overlay, append-only JSONL development fallback, conservative readiness-gate evaluation and read-only Sentinel assembly.
- `backend/main.py` — `GET /api/roadmap`, `/api/roadmap/readiness`, `/api/roadmap/activity`, `/api/roadmap/architecture`, `/api/roadmap/sentinel`, plus validated/rate-limited `POST /api/roadmap/activity`.
- `frontend/src/components/RoadmapPage.tsx` — integrated top-level `/?view=roadmap` UI with horizon lanes, dependency edges, filters, clickable inspector, readiness gates, Sentinel, activity composer and live polling.
- `docs/specs/smart-roadmap-operations.md` — operator/agent runbook for the roadmap system.
- `tests/test_smart_roadmap_api.py` — projection, overlay, validation, malformed-activity and fail-closed persistence regressions.

**Decision:** canonical YAML remains the structural source of truth; runtime operational activity is a separate append-only overlay. `node_status` is the only event type allowed to change effective status/scaffold/exit fields at read time. Generic activity is informational. This avoids silent divergence between planning structure and operational progress while still letting agents update the roadmap automatically.

**Boundary:** JSONL is a development fallback only. `ROADMAP_DATABASE_URL` currently disables writes fail-closed because database-backed persistence is future work. Sentinel reports but never mutates state. External communications, petitions, publication and commitments remain human-review-gated.

## 2026-12-05 — Product pivot: React + FastAPI becomes the primary demo surface

Scope per dispatch: React/TS frontend (`frontend/`), FastAPI backend (`backend/`),
Streamlit demoted to reference implementation (`app/main.py` untouched this pass).

**Created:**

- `backend/main.py` + `backend/requirements.txt` — FastAPI exposing
  `/api/health`, `/api/summary`, `/api/geojson`, `/api/geographies`,
  `/api/geography/{geoid}`, `POST /api/plan`. Reuses `app/services/`
  (`data_provider`, `evidence_pack`, `ai_planner`) so demo/live modes stay in
  lockstep with the Streamlit reference. CORS open for local/static hosting.
  `/api/geojson` flattens score columns into feature properties for MapLibre
  data expressions.
- `frontend/` — Vite + React 18 + TypeScript strict (`tsc -b` passes) with
  MapLibre GL (token-free Carto raster basemap), 7 toggleable derived layers
  with per-direction color ramps, missing-data rendered slate-gray and explained
  as N/A, evidence panel (original beside derived, source/vintage/confidence,
  completeness, caveats), stakeholder plan workflow (4 audiences, EN/ES,
  `template_fallback` badge), `?geoid=` deep links, county snapshot + top-priority
  list, source/vintage registry panel. API access goes through a typed,
  Result-based client (`src/api/client.ts`) — errors are values, not throws.
- `tests/test_backend_api.py` — 9 smoke tests pinning the API contract.

**Fixed during integration:**

- SRAM ingest mapping: prefix matcher had bound `low_access_population` to the
  LA *flag* and the "share" field to the vehicle flag. Re-pointed to
  `DD_SRAM_LAPOP1_10` and `DD_SRAM_lalowi1share`; pipeline re-run; LILA count now
  28 real flagged tracts.
- `/api/summary` LILA count compared float-strings to "1" → always 0; now
  float-compared (28).
- `POST /api/plan` GEOID length constraint 12 → 11 (tract GEOIDs).
- `get_planner()` returns `(planner, status)`; backend unpacks the tuple and
  forwards `provider_status` in plan metadata.
- Streamlit `pdk.Deck` stray placeholder lines removed; MapLibre style switched
  to token-free Carto tiles.

**Open items (not done this pass):**

- Root `README.md` status section still describes the Streamlit-first plan;
  needs a one-paragraph update to point at `backend/` + `frontend/`.
- Screenshots / demo video capture not yet done (`docs/specs/demo-video.md`).
- In-browser (headless) UI data-load unconfirmed; API verified by tests + HTTP.
- Gemma provider untested against a live endpoint (no credentials configured);
  `template_fallback` path fully verified instead.
