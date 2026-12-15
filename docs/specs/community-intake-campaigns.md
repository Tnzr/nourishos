# Community Intake and Campaign QR/UTM Operations

Status: prototype implementation; SQL operational persistence when configured, otherwise development fallback only
Schema versions: `nourishos.campaign_links.v1`, `nourishos.campaign_event.v1`, `nourishos.campaign_analytics.v1`, `nourishos.community_intake.v1`, `nourishos.community_intake_summary.v1`

## Purpose

NourishOS campaign artifacts should convert awareness into structured, consented community participation without autonomous outreach or invasive tracking. The implementation connects:

1. a personalized flyer/QR artifact with English, Spanish or Haitian Creole draft copy;
2. a testable scan redirect that forwards residents to a target carrying UTM campaign metadata;
3. a native community-intake form, or an operator-configured Google Forms pilot link;
4. append-only intake persistence with explicit consent and data minimization;
5. aggregate-only response counts that do not expose free text or contact details.

## Runtime flow

```mermaid
flowchart LR
    Flyer[Personalized flyer + QR] --> Scan[GET /api/campaigns/{geoid}/scan<br/>minimal scan event]
    Scan --> Target{Configured target}
    Target -->|default| Native[Native React intake]
    Target -->|pilot option| Google[Prefilled Google Form]
    Native --> API[POST /api/intake]
    API --> Validate[Validate GEOID, type, language, consent, contact permission]
    Validate --> Store[(SQL operational store<br/>or community-intake.jsonl fallback)]
    Store --> Summary[GET /api/intake/summary<br/>aggregate counts only]
    Scan --> Events[(SQL operational store<br/>or campaign-events.jsonl fallback)]
    Events --> Analytics[GET /api/campaigns/{geoid}/analytics<br/>scan + conversion aggregates]
    Google --> Sheets[Google Forms/Sheets pilot sink<br/>manual or future sync]
```

## QR and UTM contract

`GET /api/campaigns/{geoid}` returns deterministic links:

- `native_intake_url`: native intake URL including `utm_source`, `utm_medium`, `utm_campaign`, `utm_content` and `intake=1`.
- `human_readable_fallback_url`: shorter native URL without UTM parameters, suitable for print.
- `google_form_url`: present only when `GOOGLE_FORMS_INTAKE_URL` is configured.
- `qr_target_type`: `native_intake` by default, or `google_form` when explicitly configured.
- `scan_tracking_url`: server-generated scan redirect used in QR codes. It records only a minimal scan event before redirecting to the configured target. Localized flyers add a constrained `lang=en`, `lang=es` or `lang=ht` query parameter to this scan URL; native-intake redirects propagate that language into the intake link, while Google Forms targets ignore it rather than receiving an unknown form parameter.
- `review_boundary`: operators must test links before print; NourishOS never auto-submits forms.

Default UTM shape:

```text
utm_source=nourishos
utm_medium=qr
utm_campaign=food_sovereignty_{geoid}
utm_content=personalized_flyer
```

Set `PUBLIC_APP_BASE_URL` to the public frontend origin before printing artifacts; otherwise the backend request origin is used. Set `PUBLIC_API_BASE_URL` when the frontend is static and does not proxy `/api/*` to the FastAPI backend, or when a reverse proxy rewrites `Host` so the backend sees a private internal origin. QR scan tracking always uses the API origin (or backend request origin when unset), never blindly assumes the frontend origin proxies API routes.

## Google Forms pilot configuration

The native form is the default because it stores consent and campaign metadata directly. For a fast partner pilot, Google Forms can be used as the scan target:

1. Create the Google Form with fields for geography/campaign, intake type, language, message, consent, optional contact permission and optional contact.
2. Build a prefilled link in Google Forms.
3. Replace dynamic prefill values with placeholders supported by NourishOS:
   - `{geoid}`
   - `{utm_source}`
   - `{utm_medium}`
   - `{utm_campaign}`
   - `{utm_content}`
4. Set the template in `.env`, for example:

```bash
GOOGLE_FORMS_INTAKE_URL='https://docs.google.com/forms/d/e/FORM_ID/viewform?usp=pp_url&entry.123={geoid}&entry.456={utm_campaign}'
CAMPAIGN_QR_TARGET=google_form
```

5. Scan the generated flyer QR in a test environment and confirm the correct form opens with the expected prefill values before printing.

NourishOS does not submit Google Forms on behalf of residents. Response synchronization from Sheets/Forms remains a future integration; the current Google path is a scan target/pilot sink only.

## Native intake schema

`POST /api/intake` accepts:

| Field | Rule |
| --- | --- |
| `geography_id` | required 11-digit tract GEOID string |
| `intake_type` | `resident_need`, `organizer_interest`, `business_interest`, `asset_report` or `problem_report` |
| `language` | `en`, `es` or `ht` metadata |
| `message` | required 10–1200 printable chars; no null bytes |
| `community_role` | optional, max 120 chars |
| `contact` | optional, max 160 chars; rejected unless `contact_permission=true` |
| `contact_permission` | explicit permission for human follow-up |
| `consent_to_use` | must be true |
| `campaign` | optional UTM object using constrained campaign characters |

The API response deliberately omits `message` and `contact`. It returns only submission id, timestamp, review state, geography, intake type and language.

## Localization boundary

The native React intake initializes English, Spanish or Haitian Creole copy from the browser language when available, keeps the language selector before report details, scopes a language attribute to the intake region for assistive technology without mislabeling the surrounding English navigation, localizes form labels/placeholders/consent/success/privacy copy, and still submits the existing `en`, `es` or `ht` language metadata. Backend validation errors, raw campaign identifiers and source-data geography names may remain in English in this prototype.

The Spanish and Haitian Creole strings are machine-assisted drafts reviewed only for consistency, placeholder integrity, basic plain-language quality and SVG text fit. They are **not** pilot-ready community translation: a native-speaker/localization reviewer must review consent, privacy, cultural framing and plain-language clarity before public launch.

Generated flyer SVGs are available in English, Spanish and Haitian Creole through `/api/outreach/{geoid}/flyer.svg?lang=...`. Flyer headline, evidence bullets, recommended-scenario labels, launch horizon units, scan instructions, review/prototype notices and human-readable fallback URLs are localized. The flyer QR and fallback URL carry `lang` through the scan redirect into the native intake so a resident lands in the same language when the native intake is configured. Source geography names, cost scenario detail pages, operator UI, backend validation errors and institutional outreach drafts remain English in this prototype.

## Scan analytics contract

`GET /api/campaigns/{geoid}/scan` is the QR-code target printed in generated flyers. It validates the tract, rate-limits event recording, issues a temporary redirect to the server-generated native or Google Forms target, and records the minimal `qr_scan` event as post-response background work when scan persistence is enabled so slow analytics storage does not block residents. Operators cannot supply an arbitrary redirect destination.

Scan events contain only timestamp, event type, GEOID, campaign id, target type and deterministic UTM metadata. They intentionally do **not** contain IP address, user agent, referrer, cookies or identity. Counts are directional operational metrics, not precise attribution: rate limiting, privacy tools, prefetching, copied links and offline reproductions can affect them.

`GET /api/campaigns/{geoid}/analytics` returns scan counts, intake counts, medium breakdowns and scan-to-intake conversion only when enough reports exist. Conversion compares native-intake QR scans with native submissions carrying `utm_medium=qr`; outreach-packet submissions are reported separately, and Google Forms responses cannot count toward conversion until response synchronization exists. Intake medium breakdowns and conversion rates are small-cell suppressed; scan event JSONL fallback files use owner-read/write-only (`0600`) permissions.

## Privacy and persistence boundary

- When `INTAKE_DATABASE_URL` is unset, development persistence is `data/runtime/community-intake.jsonl`, ignored by git. New intake files are written owner-read/write-only (`0600`) because optional contact details may be present.
- When configured, persistence uses the SQL operational store (`nourishos_community_intake`) with indexed metadata and a canonical JSON payload. SQLite is for isolated development/tests and database files are created/tightened to owner-read/write-only (`0600`); PostgreSQL is for deployment. Unsupported schemes, connectivity problems and write errors fail closed without silently falling back to JSONL.
- Neither JSONL nor the auto-created prototype SQL schema is a complete production system of record or security audit log; production launch still needs reviewed migrations, backups, retention/deletion workflows, access control and operator export controls.
- `GET /api/intake/summary?geoid=...` exposes aggregate counts only, never free text or contact fields. Small-cell breakdowns and exact submission timestamps are suppressed to reduce re-identification risk; only date-level freshness appears when enough reports exist.
- When `CAMPAIGN_EVENTS_DATABASE_URL` is unset, development scan persistence is `data/runtime/campaign-events.jsonl`, ignored by git. When configured, scan events use the SQL operational store (`nourishos_campaign_events`). Analytics store failures never silently fall back to JSONL; scan redirects still work so residents are not blocked by analytics failure or storage latency.
- Contact is optional, stored only with explicit permission, and should be minimized or avoided in pilot materials unless follow-up is genuinely required.
- There is no public export endpoint for free text or contact data in this prototype.
- Retention, deletion requests, operator export, access control and anti-spam review queues remain required production hardening.

## Operator checklist before print or distribution

- [ ] `PUBLIC_APP_BASE_URL` matches the public frontend hostname.
- [ ] `PUBLIC_API_BASE_URL` matches the public API hostname when frontend and API are deployed separately or the proxy rewrites `Host` to a private backend origin.
- [ ] QR scan opens the intended native intake or Google Form in the selected flyer language when using native intake.
- [ ] Printed fallback URL is human-readable and resolves.
- [ ] Form consent language is visible before submission.
- [ ] Spanish/Haitian Creole intake, consent, privacy and flyer copy has native-speaker/community review.
- [ ] The artifact has one primary call to action.
- [ ] A human has reviewed the flyer copy, local evidence and target geography.
- [ ] No autonomous outreach, petition delivery or publication is implied.

## Implemented validation

Backend tests cover:

- default native QR target with UTM metadata;
- Google Forms prefilled-template substitution;
- human-readable fallback URL shape;
- intake write round trip in an isolated JSONL file;
- aggregate summary privacy boundary;
- contact rejection without explicit permission;
- SQL operational-store intake round trips and fail-closed behavior for unsupported database schemes without JSONL fallback;
- flyer SVG inclusion of evidence/review messaging and typed fallback URL;
- English/Spanish/Haitian Creole flyer variants, language propagation into native-intake scan redirects, SVG language metadata, localized launch-horizon units and no ellipsis truncation in rendered bullets;
- scan redirect behavior, minimal event content, owner-only event file permissions, SQL operational-store scan round trips and thresholded conversion analytics.
