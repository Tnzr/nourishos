# Validation Log — NourishOS

Hackathon validation evidence. Newest first. Every claim lists how it was checked.

## 2026-12-15 — Cross-geography outreach approval queue

**Added:** `GET /api/review-queue` aggregates append-only packet/email/petition/flyer decisions across ranked leads into needs-changes, rejected, partial, unreviewed and manual-handoff queues. A dedicated React queue at `/?view=review-queue` supports reviewer/token controls, notes, filters, tract navigation and explicit approve/request-changes/reject actions while treating read-error snapshots as unavailable rather than unreviewed.

**Verified (commands + outputs observed):**

- Full backend regression suite passed: `pytest tests -q` -> **92 passed**.
- Strict frontend production build passed: `cd frontend && npm run build` -> TypeScript and Vite build green.
- Smart roadmap renderer passed: `python3 scripts/render_agentic_roadmap.py` -> **25 nodes, 28 edges validated**.
- `git diff --check` passed.
- API regression tests verify initial unreviewed queues, ready/manual-handoff aggregation, needs-changes ordering, rejection blocking, compact reviewer notes, malformed JSONL error surfacing and bearer-auth 403/401 behavior for SQL-backed queue reads.
- PostgreSQL was also live-validated against a local PostgreSQL 16 container: four artifact approvals round-tripped through `sql_operational_store`, queue state read back as `ready_for_manual_handoff`, and no JSONL fallback file was created.

**Boundary:** `ready_for_manual_handoff` means all four artifact types have operator approvals; it never means NourishOS may send outreach, publish artifacts, submit petitions or contact parties autonomously. Edit-before-approval final-text snapshots, assignment/due dates, quiet-hours policies, per-user identity and production audit separation remain future work.

## 2026-12-15 — Party matching and connection workflow

**Added:** seeded outreach targets now expose evidence-bound `match_reasons`; `app/services/party_connections.py` stores append-only operator workflow events for rationale updates, approve-for-contact, defer, reject and self-reported introduction records. `GET /api/leads/{geoid}/party-connections` and `POST /api/leads/{geoid}/party-connections/{party_id}` expose token-aware, rate-limited workflow state; outreach packet target cards now provide rationale editing and explicit connection actions without sending contact automatically.

**Verified (commands + outputs observed):**

- Full backend regression suite passed: `pytest tests -q` -> **89 passed**.
- Strict frontend production build passed: `cd frontend && npm run build` -> TypeScript and Vite build green.
- Smart roadmap renderer passed: `python3 scripts/render_agentic_roadmap.py` -> **25 nodes, 28 edges validated**.
- `git diff --check` passed.
- API regression tests verify initial empty state, latest-state transitions, owner-only JSONL permissions (`0600`), rationale/status independence after editing an approved connection, rationale and outcome-note validation, SQLite SQL round trips, no JSONL fallback when SQL is configured, bearer-auth 403/401 behavior and unsupported-scheme controlled 503 failure without fallback-file creation.
- PostgreSQL was also live-validated against a local PostgreSQL 16 container: approve-for-contact and rationale-update events round-tripped through `sql_operational_store`, the workflow status remained `approved_for_contact` while the edited rationale read back, expected operational columns were present, and no JSONL fallback file was created.

**Boundary:** candidate parties are seeded demo records requiring verification. Approval never sends contact; `record_introduction` is self-reported workflow state rather than proof of partner engagement, funding commitment or CRM synchronization. Verified contact directories, outcome feedback into scoring, per-user roles and retention/deletion workflows remain future work.

## 2026-12-15 — Lead qualification status workflow

**Added:** `app/services/lead_status.py` stores append-only operator workflow events for new, researching, qualified, contacted, partner_engaged and rejected lead states. `GET /api/leads/status` and `POST /api/leads/{geoid}/status` expose token-aware, rate-limited workflow state; the React leads panel now uses shared server-side statuses instead of browser-local storage while preserving status counts, latest-event context and CSV export.

**Verified (commands + outputs observed):**

- Full backend regression suite passed: `pytest tests -q` -> **83 passed**.
- Strict frontend production build passed: `cd frontend && npm run build` -> TypeScript and Vite build green.
- Smart roadmap renderer passed: `python3 scripts/render_agentic_roadmap.py` -> **25 nodes, 28 edges validated**.
- `git diff --check` passed.
- API regression tests verify initial empty state, latest-status transitions, invalid-status rejection, owner-only JSONL permissions (`0600`), SQLite SQL round trips, no JSONL fallback when SQL is configured, bearer-auth 403/401 behavior and unsupported-scheme controlled 503 failure without fallback-file creation.
- PostgreSQL was also live-validated against a local PostgreSQL 16 container: a lead-status decision round trip used `sql_operational_store`, current state/counts read back correctly, expected operational columns were present, and no JSONL fallback file was created.

**Boundary:** status changes do not send outreach, prove partner engagement, synchronize a CRM or record funding commitments automatically. Legacy browser-local statuses are not automatically migrated into shared operational history; per-user identity, assignment, retention/deletion and verified contact-outcome integrations remain future work.

## 2026-12-15 — Outreach approval-console review state

**Added:** `app/services/outreach_review.py` stores append-only operator decisions for packet, email, petition and flyer artifacts. `GET/POST /api/outreach/{geoid}/review` expose token-aware, rate-limited review state and decision recording; generated outreach packets now embed a React approval console with artifact state chips, reviewer notes and approve/request-changes/reject actions. SQL persistence uses `OUTREACH_REVIEW_DATABASE_URL`; owner-only JSONL remains the explicit development fallback.

**Verified (commands + outputs observed):**

- Full backend regression suite passed: `pytest tests -q` -> **79 passed**.
- Strict frontend production build passed: `cd frontend && npm run build` -> TypeScript and Vite build green.
- Smart roadmap renderer passed: `python3 scripts/render_agentic_roadmap.py` -> **25 nodes, 28 edges validated**.
- `git diff --check` passed.
- API regression tests verify unreviewed initial state, latest-decision state transitions, required notes for negative decisions, owner-only JSONL permissions (`0600`), SQLite SQL round trips, no JSONL fallback when SQL is configured, bearer-auth 403/401 behavior, unsupported-scheme controlled 503 failure without fallback-file creation, and eleven valid bearer-authenticated review reads without exhausting the failed-auth quota.
- The React console visibly renders the latest blocking reviewer notes for `needs_changes`/`rejected` artifacts with actor and timestamp, so required feedback is not hidden behind status chips.
- PostgreSQL was also live-validated against a local PostgreSQL 16 container: a review decision round trip used `sql_operational_store`, review state read back correctly, expected operational columns were present, and no JSONL fallback file was created.

**Boundary:** approval state does not send outreach, publish artifacts or submit petitions. Cross-geography queues, edit-before-approval final-text snapshots, per-user identity/roles, quiet-hours policies, delivery suppression and production audit separation remain future work.

## 2026-12-14 — SQL operational persistence validation

**Added:** `app/services/operational_store.py` provides a small append-only SQL persistence adapter for canonical JSON payloads with indexed `id`, timestamp, record type and geography metadata. Community intake uses `INTAKE_DATABASE_URL`; campaign scan events use `CAMPAIGN_EVENTS_DATABASE_URL`; smart-roadmap activity uses `ROADMAP_DATABASE_URL`. When no database URL is configured, the existing JSONL development fallback remains explicit and unchanged. SQLite URLs are intended for isolated development/tests; PostgreSQL URLs are supported through `psycopg[binary]` for deployment.

**Verified (commands + outputs observed):**

- Full backend regression suite passed: `pytest tests -q` -> **74 passed**.
- Strict frontend production build passed: `cd frontend && npm run build` -> TypeScript and Vite build green.
- Smart roadmap renderer passed: `python3 scripts/render_agentic_roadmap.py` -> **25 nodes, 28 edges validated**.
- `psycopg[binary]>=3.1,<4` installed locally for driver validation; `import psycopg` succeeded with version **3.3.10**.
- SQLite round trips verified through API-level tests for community intake, campaign scan events, conversion analytics and roadmap activity.
- Read-before-write behavior is covered: reading an empty SQLite store returns empty results without creating the schema/file, then a later write creates the schema and read/write round trip succeeds.
- Unsupported database URL schemes return controlled **503** write failures and do **not** create or silently fall back to the JSONL development files.
- Database-backed roadmap activity requires `ROADMAP_OPERATOR_TOKEN` for every write, including generic notes; unauthenticated durable-note regression coverage returns **403/401** before persistence.
- Scan redirect remains non-blocking for residents: analytics persistence is deferred to post-response background work after rate limiting/validation, and failures are swallowed in that best-effort path, matching the documented privacy-aware analytics boundary.
- SQL persistence responses expose `sql_operational_store` and no local path; SQL tests assert no JSONL fallback file is created.
- Direct operational-store tests verify insertion order is preserved when record timestamps tie, because tables include a database-generated `seq` insertion sequence rather than ordering append-only history by timestamp/UUID. SQLite database files are also asserted owner-read/write-only (`0600`), and read-only SQLite snapshot files remain readable without permission mutation.

PostgreSQL was also live-validated against a local PostgreSQL 16 container: intake, scan and roadmap-activity round trips used the SQL backend, insertion order survived tied timestamps, expected columns/indexes were present, analytics read SQL-backed scan/intake events, and no JSONL fallback files were created.

**Boundary:** Auto-created tables are prototype operational storage, not a substitute for reviewed migrations, backups, retention/deletion workflows, operator access controls or a security audit log. SQLite `:memory:` URLs are rejected because short-lived per-operation connections cannot share one memory database.

## 2026-12-08 — Interactive smart agentic roadmap

**Added:** the canonical smart roadmap is now a live application surface rather than only static documentation. `GET /api/roadmap` projects `roadmap/nourishos-agentic-roadmap.yaml` with effective activity overlays; `POST /api/roadmap/activity` appends validated operational events; readiness gates, architecture metadata and a read-only Sentinel are exposed through `/api/roadmap/*`. The React top-level **Smart roadmap** view (`/?view=roadmap`) renders KPI cards, filters, horizon lanes, typed dependency edges, clickable node inspectors, measured-evidence state, gates, Sentinel findings, activity composer and recent activity with expandable metadata.

**Verified (commands + outputs observed):**

- `pytest tests -q` → **39 passed**, including roadmap schema, malformed-edge, activity-validation, overlay-progress, fail-closed database-configuration and Sentinel regression coverage.
- `cd frontend && npm run build` → strict TypeScript + Vite production build green.
- Live endpoint sweep on `127.0.0.1:8000`: `/api/roadmap`, `/api/roadmap/readiness`, `/api/roadmap/activity`, `/api/roadmap/architecture` and `/api/roadmap/sentinel` all returned HTTP 200 JSON; roadmap contained 25 nodes and 28 edges.
- Browser verification through Playwright at `/?view=roadmap`: **25 node cards rendered**, **28 dependency edges rendered**, first node inspector opened with 4 measured evidence entries, and a UI-submitted activity note appeared in the feed without a full-page reload.
- Rendered evidence capture: `assets/screenshots/roadmap_smart_view.png`.

**Persistence boundary:** no database is configured, so roadmap activity uses `data/runtime/roadmap-activity.jsonl` as a clearly labeled development fallback and not a production system of record. If `ROADMAP_DATABASE_URL` is configured before database persistence exists, writes intentionally fail closed instead of silently diverging.

**Review-hardening follow-up:** after Devin Review, the backend regression suite is **46/46 passing**. Additional verified behavior: activity overlay/readiness evaluation uses full JSONL history rather than truncating at 5,000 events; Unicode U+2028/U+2029 activity content round-trips; invalid canonical YAML returns a Sentinel diagnostic instead of a server error; `MapView` releases its MapLibre instance on view switches; empty `ROADMAP_ACTIVITY_WRITE` is treated as unset; campaign flyer evidence links to an existing artifact; and unauthenticated `node_status`/progress writes are rejected. In a no-token local demo, generic `note` writes remain available; once `ROADMAP_OPERATOR_TOKEN` is configured, all activity writes require bearer authentication, with case-insensitive bearer parsing and Unicode-safe token comparison. All token-checking authentication attempts are rate-limited before verification; accepted writes are additionally rate-limited.

## 2026-12-05 — Agentic outreach packet + QR flyer prototype

**Added:** `/api/outreach/{geoid}` generates an evidence-bound outreach packet for any tract: investment thesis, transparent scenario benefit-cost screening, seeded institutions/NGOs/community networks, outreach email/call script, petition draft, deep link, QR code and personalized SVG flyer. `/api/outreach/{geoid}/flyer.svg` serves the print-ready flyer artifact.

**Important boundary:** all target records are seeded demo records with `verification_required=true`. The packet explicitly states that NourishOS does **not** send outreach, submit petitions, contact officials or publish marketing without human verification and approval. Capital ranges are illustrative planning assumptions, not vendor quotes or validated ROI forecasts.

**Verified (commands + outputs observed):**

- `python -m pytest tests -q` → **28 passed** after adding outreach regression tests.
- `cd frontend && npm run build` → strict TypeScript + Vite production build green.
- Live server restarted after clearing a stale pre-outreach uvicorn process:
  - `/api/outreach/12086011408` → HTTP 200, `Miami-Dade Census Tract 0114.08`, recommended `Greenhouse/hydroponic workforce pilot`, 6 seeded targets, petition goal 209.
  - `/api/outreach/12086011408/flyer.svg` → HTTP 200 `image/svg+xml`, approximately 33 kB personalized flyer with QR matrix.
- Frontend leads UI now exposes an **Outreach packet** expansion per ranked lead with thesis metrics, scenario comparison, target qualification, copy/download actions and flyer preview.
- Durable generated artifact captured at `assets/screenshots/outreach_flyer_example.svg`.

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
API resources with HTTP 200. **Superseded:** the CDP capture method below
produces correct rendered screenshots, so this limitation no longer applies.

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

**ACS without an API key — and a correction.** Earlier notes in this file
claimed a Census Reporter fallback and populated income fields. That was
wrong: `fetch_acs_tracts()` caught the Census API failure and returned `{}`,
so `median_income`, `poverty_rate`, `no_vehicle_rate` and `no_internet_rate`
were empty for all 706 tracts and `score_affordability_need_score` was null
for all 706 (one of seven layers rendered uniformly gray). A real key-free
path now exists — `_fetch_acs_census_reporter()` in
`scripts/ingest_public_data.py` calls
`api.censusreporter.org/1.0/data/show/latest`, which currently resolves to the
**ACS 2024 5-year (2020–2024)** release. Two quirks: the endpoint returns 403
without a `User-Agent` header, and named releases (`acs2023_5yr`) 404, so only
`latest` works. `CENSUS_API_KEY`, when set, still routes to `api.census.gov`.

Merged into the bundled extract and rescored: median income 690/706, poverty
rate 698/706, no-vehicle 698/706, no-internet 698/706. Derived layers now
`score_affordability_need_score` 690/706 (was 0) and
`score_production_opportunity_score` 706/706 (was 698). Because the vintage
changed, every human-facing label was updated from "2019–2023" to
"2020–2024" (`frontend/src/config.ts`, `app/services/evidence_pack.py`,
`scripts/score_indicators.py`, `data/sample/source_registry.json`, whitepaper).
The `census_acs_2023` source ID is unchanged to avoid churning references.

**Interactivity:** hover tooltip (GEOID, population, active layer value, access
gap, intervention priority), hover outline, persistent selection outline,
click-to-select, and deep links `?geoid=`, `?tab=leads`, `?layer=`.

**Economic-development leads:** `/api/leads` ranks tracts where unmet need
meets production opportunity —
`0.55 × mean(access gap, affordability, health burden) + 0.45 × production
opportunity`, with per-lead drivers and rationale. The left panel's "Dev leads"
tab lists them with LILA badges and a local outreach pipeline
(Identified → Contacted → Engaged → Committed → Declined) persisted in
localStorage, plus CSV export for handing to the council. Labeled as a
screening heuristic, not an impact forecast.

**Verification (final):** `pytest tests -q` → **26 passed**. New regression test
`test_all_derived_layers_have_data` asserts every score column is populated for
≥90% of the 706 features; run against the previously committed CSV it fails
(affordability 0/706, threshold 635). `npm run build` → strict TS + Vite green.
Over HTTP: `/api/geojson` 706 features with affordability 690 and production
opportunity 706; `/api/health` reports demo mode.

**Screenshot method that works:** Chrome's `--screenshot` with
`--virtual-time-budget` captures a blank WebGL canvas (the map draws shortly
after the budget expires), which is why earlier capture attempts showed an
empty map while the DOM was fully populated. Driving Chrome via CDP
(`Page.navigate`, wait ~12 s, then `Page.captureScreenshot`) renders correctly.
Artifacts: `assets/screenshots/map_default_cdp.png` (746 tract features
reported rendered by `queryRenderedFeatures`; all 706 tracts colored, county
snapshot 706 / mean FS 49.9 / 28 LILA) and
`assets/screenshots/map_affordability_cdp.png`
(`?layer=affordability&geoid=12086011408`, detail panel showing derived
Affordability Need 94.3 beside original median household income $38,827 and
poverty rate 36.73%, ACS 2020–2024, high confidence).

## 2026-11-16 — Documentation package audit

See `TECHNICAL_AUDIT_REPORT.md` history: `next build` clean (6 routes), `tsc --noEmit` 0 errors,
route sweeps 7/7 local + 6/6 production. (Medi-AI sibling project, kept for provenance.)

## 2026-12-13 — Community intake + campaign QR/UTM development slice

**Implemented:** campaign link service, native React intake route, consented intake API, aggregate-only intake summary, Google Forms prefilled-link configuration path, outreach-packet intake link, printed human-readable fallback URL, operations documentation and smart-roadmap evidence updates.

**Validation:**
- `pytest tests -q` → **53 passed**.
- `python -m py_compile app/services/campaigns.py app/services/outreach.py backend/main.py` → clean.
- `(cd frontend && npm run build)` → strict TypeScript + Vite production build green; existing bundle-size warning remains.
- `python scripts/render_agentic_roadmap.py roadmap/nourishos-agentic-roadmap.yaml roadmap/nourishos-agentic-roadmap.generated.md` → validated **25 nodes, 28 edges** and regenerated the projection.
- `pytest tests/test_agentic_roadmap.py -q` → **5 passed**.

**Behavior verified by tests:**
- `GET /api/campaigns/{geoid}` defaults to native intake with UTM metadata.
- `GOOGLE_FORMS_INTAKE_URL` templates substitute `{geoid}` and UTM placeholders; QR target remains native unless `CAMPAIGN_QR_TARGET=google_form`.
- `human_readable_fallback_url` is the shorter native intake URL without UTM parameters.
- `POST /api/intake` validates consent, intake type, language metadata, message length/printable characters, GEOID existence and contact-permission consistency.
- `GET /api/intake/summary` returns aggregate counts only and omits free text/contact data; dimensions containing small cells, small-cell breakdowns and exact timestamps are privacy-suppressed rather than inferable by subtraction.
- Intake JSONL files are created owner-read/write-only (`0600`).
- FastAPI validation arrays are converted to safe strings before React renders them.
- Long public fallback URLs are printed completely in flyer SVG output rather than ellipsized.
- Intake writes fail closed when `INTAKE_DATABASE_URL` is configured because database persistence is not implemented.
- Flyer SVG output includes human-review messaging and a typed native fallback URL.

**Known boundaries:**
- JSONL persistence is a development fallback, not a production system of record.
- The intake UI now includes draft Spanish/Haitian Creole copy tied to the preferred-language selector. These translations are machine-assisted drafts and still require native-speaker/community review before pilot launch.
- UTM campaign metadata is captured when present in the native intake URL. Outreach-packet clicks use distinct `utm_medium=outreach_packet` attribution rather than flyer QR attribution. QR scan instrumentation was added after this section and is validated in the 2026-12-13 scan-analytics entry below.
- Google Forms support is currently a prefilled scan-target/pilot sink only; no Sheets/Forms response synchronization is implemented.
- No automated outreach, petition delivery or public form submission is performed.

## 2026-12-13 campaign scan analytics validation

- Full backend regression suite passed: `pytest tests -q` -> **58 passed**.
- Strict frontend production build passed. Existing Vite chunk-size warning remains a non-blocking bundle-size warning.
- Smart roadmap renderer validates **25 nodes, 28 edges**; roadmap-focused tests **5 passed**.
- `GET /api/campaigns/{geoid}/scan` returns a 307 redirect only to server-generated native or configured Google Forms targets; operators cannot supply arbitrary redirect URLs.
- Scan-event JSONL development persistence is owner-read/write-only (`0600`) and validated to exclude IP address, user agent and referrer fields.
- Campaign analytics validates thresholded scan-to-intake conversion: conversion percentages are absent below the small-cell threshold and computed once enough native QR scans/intakes exist. Regression coverage confirms outreach-packet submissions and Google Forms scans do not inflate QR conversion, and conversion is suppressed when a hidden non-QR cohort could be inferred by subtraction.
- Scan tracking uses the backend request origin by default and `PUBLIC_API_BASE_URL` when configured, so static frontend deployments do not produce dead QR scan URLs.
- `git diff --check` passed.

Remaining boundaries: scan counts are directional rather than exact attribution because rate limiting, prefetching, copied links, privacy tools and offline reproduction can affect them. Production database persistence, placement-level creative variants, reviewer queues, deletion/retention workflows and Sheets synchronization remain unimplemented.

## 2026-12-14 localized intake validation

- Full backend regression suite passed: `pytest tests -q` -> **58 passed**.
- Strict frontend production build passed. Existing Vite chunk-size warning remains a non-blocking bundle-size warning.
- Smart roadmap renderer validates **25 nodes, 28 edges**; roadmap-focused tests **5 passed**.
- English, Spanish and Haitian Creole localization tables have matching typed keys and each preserves the `{geoid}`, `{count}` and `{id}` template placeholders exactly once.
- The intake page initializes Spanish/Haitian Creole copy from the browser language when available, places language selection before report details, and scopes the correct `lang` attribute to the intake region without mislabeling surrounding English navigation.
- `git diff --check` passed.

Remaining boundary: Spanish/Haitian Creole copy is a machine-assisted draft reviewed for consistency, not yet native-speaker/community reviewed. Backend validation errors, raw campaign identifiers and source-data geography names may remain in English. DeepSeek translation drafting cost for this slice: **$0.004529**.

## 2026-12-14 localized campaign flyer validation

- Full backend regression suite passed: `pytest tests -q` -> **62 passed**.
- Strict frontend production build passed. Existing Vite chunk-size warning remains a non-blocking bundle-size warning.
- Smart roadmap renderer validates **25 nodes, 28 edges** after adding localized-flyer evidence.
- English, Spanish and Haitian Creole flyer SVG variants return `xml:lang` metadata, localized headline/evidence/review copy, localized launch-horizon units and language-specific fallback URLs.
- Flyer scan redirects propagate supported `lang` values into native-intake targets and ignore unsupported values; Google Forms targets do not receive an unknown language parameter.
- Native intake initialization honors an explicit `lang` query parameter before browser-language detection.
- Localized flyer preview/download links resolve through the same configured API base as other frontend API calls when `VITE_API_BASE` is set for static hosting.
- Rendered CairoSVG review of the sample English, Spanish and Haitian Creole flyers found no QR/text overlap, no heading collision and no ellipsis truncation in the evidence bullets after text fitting adjustments.
- `git diff --check` passed.

Remaining boundary: Spanish/Haitian Creole flyer copy is a machine-assisted draft reviewed with DeepSeek for major plain-language/meaning issues, not yet native-speaker/community reviewed. Operator UI, institutional outreach drafts, raw campaign identifiers and source-data geography names may remain in English. DeepSeek translation-review cost for this slice: **$0.001399**.
