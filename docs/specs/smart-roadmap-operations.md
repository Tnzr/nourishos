# NourishOS Interactive Smart Roadmap Operations Guide

## 1. Purpose and operating principles

This guide explains how to operate NourishOS's implemented interactive smart agentic roadmap: the canonical YAML structure, append-only activity overlay, FastAPI service, React UI, Sentinel inspection, review gates, and verification workflow.

Operating principles:

- **YAML is canonical.** The structural source is `roadmap/nourishos-agentic-roadmap.yaml`. Markdown/Mermaid projections are generated, not edited.
- **Activity is an overlay.** Live operational state is an append-only activity stream overlaid at read time. Current implementation uses the SQL operational store when `ROADMAP_DATABASE_URL` is configured, otherwise `data/runtime/roadmap-activity.jsonl` as a clearly labeled development fallback. JSONL is not a production system of record.
- **State changes are validated.** Node structural state comes from YAML. Effective status/scaffold/exit status can be overlaid by the latest validated `node_status` activity events. Generic activity does not alter node state.
- **Implementation evidence and real-world validation stay separate.** Scaffold percent means implementation evidence exists. Exit status means real-world validation. They must remain visually separate.
- **Evidence must be labeled.** Use only: Measured, Estimated, Projected, Modeled.
- **Activity and audit are separate.** Operational activity may be operator-visible. Security-sensitive audit events are restricted and are not part of this feed.
- **External actions remain human-review-gated.** External communications, petition delivery, publication, funding commitments, and partner commitments are not automated.
- **Sentinel is read-only.** It reports issues; it never mutates state.
- **Writes fail closed when persistence is uncertain.** SQL write/read errors or unsupported database URL schemes surface as store errors; they never silently fall back to JSONL.
- **State/progress/approval writes require operator authentication.** Configure `ROADMAP_OPERATOR_TOKEN` and send it as a bearer token. Database-backed writes always require it, including generic notes. Without a database, only generic `note` writes are available in the local demo when no token is configured; once configured, all writes require it.

## 2. Architecture overview

The React UI is integrated at the top-level Smart roadmap view (`?view=roadmap`), not a standalone prototype. It polls every 15 seconds and can append activity without a full-page reload. The backend service is `app/services/roadmap.py`; API routes are in `backend/main.py`.

```mermaid
flowchart LR
  YAML["roadmap/nourishos-agentic-roadmap.yaml<br/>canonical structure"] --> SVC["app/services/roadmap.py<br/>FastAPI roadmap service"]
  ACT["SQL operational store when configured<br/>otherwise roadmap-activity.jsonl<br/>append-only development fallback"] --> SVC
  SVC --> API["backend/main.py<br/>GET/POST /api/roadmap*"]
  API --> UI["React UI<br/>?view=roadmap<br/>top-level Smart roadmap view"]
  SVC --> SEN["Sentinel<br/>read-only inspection"]
  SEN -. reports only .-> UI
  DB[("PostgreSQL or SQLite operational store<br/>small append-only schema")] -. configured through ROADMAP_DATABASE_URL .-> SVC
```

Sentinel reports schema errors, malformed activity lines, unsafe live-mode JSONL fallback, missing measured local evidence, completed work without measured evidence, and blocked readiness gates. It never mutates state.

## 3. Data model and status semantics

Existing roadmap tracks:

`technical`, `data`, `venture`, `social_initiative`, `agentic_marketing`, `governance`

Existing node kinds:

`phase`, `submodule`, `workstream`, `decision`, `artifact`, `evidence`, `gate`

Existing edge types:

`depends_on`, `informs`, `blocks`, `produces`, `validates`, `supersedes`

Dependency arrows point prerequisite -> dependent.

| Concept | Source / behavior |
|---|---|
| Node structure | Canonical YAML at `roadmap/nourishos-agentic-roadmap.yaml` |
| Effective status/scaffold/exit status | Overlaid by latest validated `node_status` activity events |
| Generic activity | Appears in feed/history; does not alter node state |
| Scaffold percent | Implementation evidence exists; keep separate from exit status |
| Exit status | Real-world validation; keep separate from scaffold percent |
| Evidence labels | Measured, Estimated, Projected, Modeled |
| Activity feed | Operational activity; may be operator-visible |
| Audit | Separate security-sensitive stream; not part of this feed |

## 4. API reference

Routes are implemented in `backend/main.py`; roadmap behavior is in `app/services/roadmap.py`.

| Method | Path | Use | Mutation safety |
|---|---|---|---|
| GET | `/api/roadmap` | Read roadmap structure and effective read-time overlay | Read-only |
| GET | `/api/roadmap/readiness` | Read readiness gates | Read-only |
| GET | `/api/roadmap/activity` | Read activity feed | Read-only |
| POST | `/api/roadmap/activity` | Append validated activity event | Mutates append-only activity; write-gated, bearer-token protected for state/progress/approval events, and validated; only validated `node_status` can affect effective node state |
| GET | `/api/roadmap/architecture` | Read schema, node/edge types, activity model, persistence mode, endpoint list and review boundary | Read-only |
| GET | `/api/roadmap/sentinel` | Read Sentinel report | Read-only; Sentinel never mutates state |

## 5. Activity event conventions

POST JSON body fields are exactly: `type`, `node`, `actor`, `text`, `details`. State/progress/approval events require `Authorization: Bearer $ROADMAP_OPERATOR_TOKEN`; database-backed writes always require it, including generic notes; once `ROADMAP_OPERATOR_TOKEN` is configured, all writes require it.

| Field | Convention |
|---|---|
| `type` | Use `node_status` for validated state overlays. Other activity is generic and must not be treated as a state mutation. |
| `node` | Existing roadmap node id. Unknown node ids are rejected by validation. |
| `actor` | Named operator or agent identifier. Do not include secrets or unnecessary personal data. |
| `text` | Short human-readable operational note. |
| `details` | JSON object. Validation rejects non-string keys, NaN/Infinity, null bytes and deep/oversized objects. Unknown top-level `node` ids are rejected separately. |
| `details` for `node_status` | Supports only `status`, `scaffold_pct`, `exit_status`, `evidence_text`, `evidence_url`, `note`. |

Readiness gates use conservative explicit activity conventions. Absence of evidence is not a pass:

`pilot_partner_agreed`, `consent_reviewed`, `creative_approved`, `qr_target_tested`, `forms_verified`, `opt_out_channel_active`, `contact_directory_verified`, `approval_console_active`, `deliverability_configured`, `audit_logging_enabled`, `grant_applicant_confirmed`, `grant_evidence_reviewed`, `grant_budget_approved`, `grant_integrity_reviewed`.

## 6. How operators log progress in UI

1. Open the top-level Smart roadmap view: `?view=roadmap`.
2. Use the KPI strip, filters, dependency flow by horizon, and node inspector with methodology/evidence/dependencies/last activity.
3. Review readiness gates and Sentinel before logging status claims.
4. Use the activity composer to append an event without a full-page reload.
5. For state overlays, select `type: node_status` and provide only supported detail keys. Keep scaffold percent and exit status visually separate.
6. Include evidence text/URL and a note where relevant. Use evidence labels accurately.
7. Confirm in the recent activity feed; expandable metadata is available.
8. Do not place secrets, restricted audit data, or unnecessary personal data in activity.

## 7. How agents should append activity via curl

Use environment placeholders; never put secrets in the payload. Replace placeholder values with schema-valid values before real use.

```bash
curl -sS -X POST "$NOURISHOS_BASE_URL/api/roadmap/activity" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $ROADMAP_OPERATOR_TOKEN" \
  --data '{
    "type": "node_status",
    "node": "tech-roadmap-system",
    "actor": "agent:example",
    "text": "Placeholder operational note; replace with verified evidence-linked update.",
    "details": {
      "status": "in_progress",
      "scaffold_pct": 75,
      "exit_status": "in_progress",
      "evidence_text": "Placeholder evidence summary.",
      "evidence_url": "https://example.invalid/evidence",
      "note": "Placeholder values only; no secrets."
    }
  }'
```

Writes are enabled by default only in demo/development mode, or automatically when `ROADMAP_DATABASE_URL` is configured. Outside demo without a database, set `ROADMAP_ACTIVITY_WRITE=true` deliberately. Configure `ROADMAP_OPERATOR_TOKEN` for state/progress/approval writes, all database-backed writes and all writes in shared deployments. `ROADMAP_DATABASE_URL` supports `sqlite:///relative-or-absolute.db` for isolated development/tests and PostgreSQL URLs for deployment; unsupported schemes or write errors fail closed instead of silently falling back. `ROADMAP_ACTIVITY_PATH` can relocate the JSONL development fallback.

## 8. How to add or revise roadmap nodes/edges safely

1. Edit only `roadmap/nourishos-agentic-roadmap.yaml`.
2. Do not edit generated Markdown/Mermaid projections; regenerate them with `python scripts/render_agentic_roadmap.py`.
3. Use existing tracks, node kinds, and edge types unless the schema is deliberately extended.
4. Preserve dependency direction: prerequisite -> dependent.
5. Keep structural definitions in YAML; use activity events for runtime overlays, not YAML edits for operational activity.
6. Validate the YAML and inspect Sentinel for schema errors.
7. Run regression tests: `tests/test_smart_roadmap_api.py` and `tests/test_agentic_roadmap.py`.
8. Check the UI at `?view=roadmap` and confirm dependency flow, node inspector, readiness gates, and Sentinel remain accurate.

## 9. Security, privacy, and review gates

- External communications, petition delivery, publication, funding commitments, and partner commitments remain human-review-gated. Do not claim external outreach is automated.
- Activity and audit are separate. Security-sensitive audit events are restricted and are not part of this feed.
- Do not put secrets, credentials, restricted audit data, or unnecessary personal data into activity payloads.
- POST `details` validation rejects non-string keys, NaN/Infinity, null bytes and deep/oversized objects. Unknown top-level `node` ids are rejected separately. `node_status` details support only `status`, `scaffold_pct`, `exit_status`, `evidence_text`, `evidence_url`, and `note`.
- Activity writes are process-rate-limited (30 per minute per client by default). Generic local-demo `note` writes may be unauthenticated only when no operator token or database is configured; state/progress/approval writes and all database-backed writes always require `ROADMAP_OPERATOR_TOKEN`.
- Readiness gates use explicit activity conventions; absence of evidence is not a pass.
- Sentinel is read-only and reports issues without mutating state.
- SQL persistence fails closed on write errors, unsupported URL schemes or driver/configuration problems; it does not silently fall back to JSONL.

## 10. Deployment and persistence notes

- When `ROADMAP_DATABASE_URL` is unset, persistence is a development fallback: `data/runtime/roadmap-activity.jsonl`. It is an append-only operational stream overlaid at read time and is **not** a production system of record.
- When configured, the operational store is a small auto-created append-only SQL schema (`nourishos_roadmap_activity`) storing indexed metadata plus the canonical JSON payload. SQLite is intended for isolated development/tests; PostgreSQL is intended for deployment. Auto-created prototype schema is not a replacement for reviewed production migrations, backups, retention or access-control hardening.
- Writes are enabled by default only in demo/development mode. Outside demo, require `ROADMAP_ACTIVITY_WRITE=true`.
- Configure `ROADMAP_OPERATOR_TOKEN` as an environment secret, never in the repository or activity payloads. State/progress/approval writes and all database-backed writes require it; once configured, every activity write requires the bearer token.
- `ROADMAP_ACTIVITY_PATH` can relocate the JSONL file.
- If the configured database is unavailable or unsupported, writes fail closed rather than silently falling back.
- UI polling is every 15 seconds; activity composer submissions append without a full-page reload.
- Backend service: `app/services/roadmap.py`. API routes: `backend/main.py`.

## 11. Troubleshooting

| Symptom | Checks |
|---|---|
| UI not showing latest activity | Wait for 15-second poll or refresh; verify `GET /api/roadmap/activity`; check UI view is `?view=roadmap`. |
| POST activity rejected | Validate body fields are exactly `type`, `node`, `actor`, `text`, `details`; use known node id; remove non-string keys, NaN/Infinity, null bytes, deep/oversized objects. |
| POST activity forbidden/disabled | Confirm demo/development mode, or set `ROADMAP_ACTIVITY_WRITE=true` deliberately outside demo. If `ROADMAP_DATABASE_URL` is configured, check database connectivity, URL scheme and write permissions; write failures intentionally fail closed. Without a database, check `ROADMAP_ACTIVITY_PATH`. For state/progress/approval events and all database-backed writes, configure and send `ROADMAP_OPERATOR_TOKEN` as a bearer token. |
| Node state not changing | Generic activity does not alter state. Use validated `node_status`; check the latest validated event. |
| `node_status` rejected | Use only `status`, `scaffold_pct`, `exit_status`, `evidence_text`, `evidence_url`, `note` in `details`. |
| Sentinel reports schema errors | Fix `roadmap/nourishos-agentic-roadmap.yaml`; do not edit generated projections. |
| Sentinel reports malformed activity records | Inspect the configured SQL store or `data/runtime/roadmap-activity.jsonl` fallback; do not treat the fallback as production record. |
| Sentinel reports unsafe live-mode JSONL fallback | Configure `ROADMAP_DATABASE_URL` or disable writes; SQL write failures must fail closed. |
| Readiness gate blocked | Add explicit reviewed gate activity using the documented conventions; absence of evidence is not a pass. |
| Security audit event absent from feed | Expected: audit is separate and restricted; activity feed is not audit. |

## 12. Verification checklist

- [ ] Canonical YAML is `roadmap/nourishos-agentic-roadmap.yaml`; generated Markdown/Mermaid projections were not hand-edited.
- [ ] UI is the top-level Smart roadmap view at `?view=roadmap`, not a standalone prototype.
- [ ] UI polls every 15 seconds and activity composer appends without full-page reload.
- [ ] API routes in `backend/main.py` respond as documented; service behavior is in `app/services/roadmap.py`.
- [ ] `node_status` overlays effective status/scaffold/exit; generic activity does not alter node state.
- [ ] Scaffold percent and exit status are visually separate; evidence labels are correct.
- [ ] Sentinel is read-only and reports the documented issue classes.
- [ ] Readiness gates use explicit conventions; no absence-as-pass.
- [ ] Activity and audit remain separate; no restricted audit events in the activity feed.
- [ ] External actions remain human-review-gated; no automated outreach claims.
- [ ] Writes are correctly gated; `ROADMAP_ACTIVITY_WRITE` and `ROADMAP_ACTIVITY_PATH` are understood.
- [ ] JSONL is labeled development-only; configured SQL persistence is labeled prototype operational storage and fails closed on errors.
- [ ] `tests/test_smart_roadmap_api.py` and `tests/test_agentic_roadmap.py` pass.
- [ ] No secrets or unnecessary personal data are present in activity payloads.

## 13. Near-term implementation backlog tied to existing node ids

| Node id | Near-term backlog |
|---|---|
| `tech-roadmap-system` | Harden SQL activity persistence with reviewed migrations, backups, retention and access controls; strengthen canonical validation and generated-projection regression checks. |
| `tech-live-data-foundation` | Implement scheduled Snowflake/raw-source refresh with live/demo lineage evidence. |
| `tech-civic-directory` | Add verified contact-directory evidence conventions and validation coverage. |
| `tech-lead-qualification` | Define measurable lead-qualification evidence and activity conventions. |
| `tech-investment-thesis` | Capture thesis review artifacts and evidence links. |
| `tech-party-matching` | Add tested matching evidence and consent-safe review gates. |
| `tech-community-intake` | Verify intake forms and opt-out channel evidence. |
| `tech-google-forms` | Add `forms_verified` gate evidence and API regression coverage. |
| `tech-petition-workflow` | Add petition-delivery human-review gate and tested QR target evidence. |
| `tech-qr-utm` | Add `qr_target_tested` evidence and UTM validation checks. |
| `tech-generated-art` | Add `creative_approved` human-review evidence. |
| `tech-outreach-console` | Add `approval_console_active` and `deliverability_configured` evidence. |
| `tech-campaign-analytics` | Add measured campaign analytics evidence and labeling checks. |
| `tech-crm-sync` | Add `contact_directory_verified` and CRM sync safety checks. |
| `tech-security-privacy` | Add `audit_logging_enabled` evidence and audit/activity separation checks. |
| `tech-sentinel` | Expand read-only Sentinel checks for malformed activity and unsafe fallback. |
| `venture-discovery` | Add `pilot_partner_agreed` evidence conventions with human review. |
| `venture-paid-pilot` | Define pilot agreement scope, buyer/partner roles, success criteria and validation evidence. |
| `venture-grant-alignment` | Add `grant_applicant_confirmed`, `grant_evidence_reviewed`, `grant_budget_approved`, and `grant_integrity_reviewed` gates. |
| `venture-partnerships` | Add partner-commitment human-review gate and evidence tracking. |
| `venture-revenue-validation` | Add measured revenue-validation evidence. |
| `social-impact-measurement` | Add measured social-impact evidence and separate projections/modeled values. |
| `social-public-transparency` | Add public-transparency review gate and publication human review. |
| `marketing-campaign-ops` | Add campaign approval evidence; keep external communications human-gated. |
| `marketing-awareness-intake-loop` | Add verified intake loop, opt-out channel, and measured evidence. |
