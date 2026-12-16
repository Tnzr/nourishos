# Integration Log

Implementation decisions and cross-agent integration points. Newest first.

## 2026-12-15 — Cross-geography outreach approval queue

**Created/integrated:**

- `app/services/outreach_review.py` — `review_queue()` aggregates append-only artifact decisions across ranked leads into needs-changes, rejected, partial, unreviewed and manual-handoff queue states with compact reviewer metadata and fail-visible store errors.
- `backend/main.py` — `GET /api/review-queue` exposes the queue through the same operator credential model as per-tract outreach review state.
- `frontend/src/components/ReviewQueuePage.tsx` and `frontend/src/App.tsx` — a dedicated `/?view=review-queue` operator view provides reviewer/token controls, notes, queue/artifact/GEOID filters, tract navigation and explicit approve/request-changes/reject actions.
- `docs/specs/outreach-review-console.md` — queue API, UI behavior, fail-closed read-error semantics and remaining production boundaries are documented.
- `tests/test_outreach_review_queue.py` — regression coverage for cross-geography statuses, ordering, compact notes, malformed-store error surfacing and SQL-backed operator authentication.

**Decision:** the queue is derived from the same append-only review event store used by per-tract artifact review rather than introducing a separate mutable queue table. This keeps one audit-oriented source of truth and makes `ready_for_manual_handoff` a computed state, not permission to send.

**Boundary:** queue approval never sends outreach, publishes artifacts, submits petitions or authorizes autonomous contact. Edit-before-approval final-text snapshots, assignment/due dates, quiet-hours policies, per-user identity and production audit separation remain future work.

## 2026-12-15 — Party matching and connection workflow

**Created/integrated:**

- `app/services/party_connections.py` — validates and persists append-only party connection events for operator-edited rationale, approve-for-contact, defer, reject and self-reported introduction records. SQL persistence uses `PARTY_CONNECTION_DATABASE_URL`; owner-only JSONL remains the explicit development fallback.
- `backend/main.py` — `GET /api/leads/{geoid}/party-connections` and `POST /api/leads/{geoid}/party-connections/{party_id}` expose token-aware, rate-limited workflow reads/writes for seeded target IDs.
- `app/services/outreach.py` — seeded party matches now carry concise evidence-bound `match_reasons` in addition to fit scores and verification boundaries.
- `frontend/src/components/OutreachPacketView.tsx` — target cards now expose match rationale, operator-rationale editing, explicit connection actions, latest-event context and shared-state reload/auth failure handling.
- `docs/specs/party-connection-workflow.md` — operational contract, action semantics, persistence, authentication and production-boundary documentation.
- `tests/test_party_connections_api.py` — regression coverage for JSONL round trips, rationale/status independence, validation requirements, SQLite persistence, bearer authentication and unsupported-scheme fail-closed behavior.

**Decision:** party matching reuses the existing seeded outreach-target directory rather than pretending there is a verified CRM or partner network. Connection state is keyed by seeded party ID and stored as append-only events. `update_rationale` events are independent rationale overlays, so editing a reason does not revert an earlier approve/defer/reject/introduction workflow state.

**Boundary:** candidate parties are demo seeds requiring verification. Approval never sends contact; introduction records are operator attestations about activity outside NourishOS and never prove partner engagement, funding commitments or CRM synchronization automatically.

## 2026-12-15 — Durable lead qualification status workflow

**Created/integrated:**

- `app/services/lead_status.py` — validates and persists append-only lead status events for new, researching, qualified, contacted, partner_engaged and rejected workflow states. SQL persistence uses `LEAD_STATUS_DATABASE_URL`; owner-only JSONL remains the explicit development fallback.
- `backend/main.py` — `GET /api/leads/status` and `POST /api/leads/{geoid}/status` expose token-aware, rate-limited workflow reads/writes with controlled validation/persistence failures.
- `frontend/src/components/LeadsPanel.tsx` — the leads pipeline now uses shared server-side statuses rather than browser-local storage, with operator/token access controls, status counts, latest-event context and CSV export.
- `docs/specs/lead-status-workflow.md` — operational contract, authentication, persistence and CRM/production-boundary documentation.
- `tests/test_lead_status_api.py` — regression coverage for JSONL round trips, invalid statuses, SQLite persistence, bearer authentication and unsupported-scheme fail-closed behavior.

**Decision:** status changes are append-only events rather than mutable lead rows. This preserves operator history and keeps the workflow compatible with the same small SQL operational store used by intake, scan analytics, roadmap activity and outreach review. The implementation intentionally does not migrate legacy browser-local statuses automatically because silently writing old local state into shared operational history could misattribute another operator's work.

**Boundary:** statuses are self-reported workflow state only. They never send outreach, prove partner engagement, synchronize a CRM or record funding commitments automatically. Per-user identity, assignment, retention/deletion and verified contact-outcome integrations remain future work.

## 2026-12-15 — Outreach approval-console review state

**Created/integrated:**

- `app/services/outreach_review.py` — validates and persists append-only artifact review decisions for packet, email, petition and flyer artifacts. SQL persistence uses `OUTREACH_REVIEW_DATABASE_URL`; owner-only JSONL remains the explicit development fallback.
- `backend/main.py` — `GET/POST /api/outreach/{geoid}/review` expose token-aware, rate-limited review state and decision recording with controlled validation/persistence failures.
- `frontend/src/components/OutreachPacketView.tsx` — generated outreach packets now embed an operator console showing artifact state chips and recording approve/request-changes/reject decisions without sending outreach.
- `docs/specs/outreach-review-console.md` — operational contract, authentication, persistence and production-boundary documentation.
- `tests/test_outreach_review_api.py` — regression coverage for JSONL round trips, negative-decision notes, SQLite persistence, bearer authentication and unsupported-scheme fail-closed behavior.

**Decision:** the first console slice records review state per artifact inside the existing packet workflow rather than adding a cross-geography queue. This keeps the implementation small while establishing the durable append-only decision model needed before CRM sync or delivery integrations. The console reuses the prototype `ROADMAP_OPERATOR_TOKEN` credential when present instead of introducing a parallel operator secret.

**Boundary:** approval state does not authorize autonomous contact. Cross-geography queues, edit-before-approval final-text snapshots, per-user identity/roles, quiet-hours policies, delivery suppression and production audit separation remain future work.

## 2026-12-14 — SQL operational persistence for intake, campaign events and roadmap activity

**Created/integrated:**

- `app/services/operational_store.py` — small append-only SQL adapter storing canonical JSON payloads beside indexed `id`, timestamp, record type and geography metadata. SQLite is supported for isolated development/tests; PostgreSQL is supported through psycopg for deployment. Database URLs and driver details are not exposed to API callers.
- `app/services/campaigns.py` — community intake and campaign scan events now use `INTAKE_DATABASE_URL` / `CAMPAIGN_EVENTS_DATABASE_URL` when configured, while preserving the explicit JSONL development fallback when no database is configured.
- `app/services/roadmap.py` — roadmap activity now uses `ROADMAP_DATABASE_URL` when configured with the same operational-store behavior.
- `backend/main.py` — operational-store failures become controlled 503 responses for writes, while scan redirects still continue even if analytics persistence fails.
- Regression coverage for SQLite round trips, owner-only SQLite database-file permissions, insertion-order preservation when timestamps tie, read-before-write behavior without schema side effects, read-only SQLite snapshot access, analytics over SQL-backed records and unsupported-scheme fail-closed behavior without silent JSONL fallback.

**Decision:** the first operational schema is intentionally small and append-only. It creates the prototype tables automatically so pilots can persist structured records without a separate migration service, but production hardening still requires reviewed migrations, backups, retention/deletion workflows, operator export/access control and audit separation.

**Boundary:** configuring a database no longer disables writes merely because persistence is unimplemented. However, unsupported schemes, connectivity errors or write failures still fail closed rather than silently diverging to JSONL. Scan analytics remain privacy-minimal and directional.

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
