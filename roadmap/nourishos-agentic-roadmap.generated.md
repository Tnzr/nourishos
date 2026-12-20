# NourishOS Smart Agentic Economic-Development Roadmap — Generated Graph Projection

This file is generated from `roadmap/nourishos-agentic-roadmap.yaml` by `scripts/render_agentic_roadmap.py`. Edit the YAML, not this projection.

## Dependency flow

```mermaid
flowchart LR
  n_tech_roadmap_system["Canonical smart roadmap system\nin_progress · scaffold 80% · exit in_progress"]
  n_tech_live_data_foundation["Live Snowflake data foundation\nin_progress · scaffold 55% · exit blocked"]
  n_tech_civic_directory["Civic institution, NGO and organizer directory\nplanned · scaffold 20% · exit not_started"]
  n_tech_lead_qualification["Lead qualification and opportunity scoring engine\nin_progress · scaffold 70% · exit in_progress"]
  n_tech_investment_thesis["Evidence-bound local investment thesis generator\nin_progress · scaffold 55% · exit in_progress"]
  n_tech_party_matching["Party matching and connection workflow\nin_progress · scaffold 45% · exit in_progress"]
  n_tech_community_intake["Community intake and needs-reporting forms\nin_progress · scaffold 65% · exit in_progress"]
  n_tech_google_forms["Google Forms and Sheets pilot integration\nin_progress · scaffold 20% · exit in_progress"]
  n_tech_petition_workflow["Petition drafting, signature intake and review workflow\nin_progress · scaffold 35% · exit in_progress"]
  n_tech_qr_utm["QR code and UTM campaign link infrastructure\nin_progress · scaffold 85% · exit in_progress"]
  n_tech_generated_art["Region-personalized generated art and flyer pipeline\nin_progress · scaffold 35% · exit in_progress"]
  n_tech_outreach_console["Outreach approval console\nin_progress · scaffold 55% · exit in_progress"]
  n_tech_campaign_analytics["Campaign response analytics and learning loop\nin_progress · scaffold 35% · exit in_progress"]
  n_tech_crm_sync["CRM and Snowflake synchronization\nplanned · scaffold 0% · exit not_started"]
  n_tech_security_privacy["Security, privacy, consent and deliverability controls\nplanned · scaffold 10% · exit not_started"]
  n_tech_sentinel["Sentinel consistency and safety inspector\nin_progress · scaffold 45% · exit in_progress"]
  n_venture_discovery["Customer discovery and design-partner recruitment\nplanned · scaffold 10% · exit not_started"]
  n_venture_paid_pilot["First paid community pilot\nplanned · scaffold 5% · exit not_started"]
  n_venture_grant_alignment["Grant and public-funding alignment\nplanned · scaffold 20% · exit not_started"]
  n_venture_partnerships["Partnership and coalition development\nplanned · scaffold 10% · exit not_started"]
  n_venture_revenue_validation["Revenue model and procurement validation\nplanned · scaffold 10% · exit not_started"]
  n_social_impact_measurement["Community outcome and impact measurement\nplanned · scaffold 5% · exit not_started"]
  n_social_public_transparency["Public transparency and community representation\nin_progress · scaffold 35% · exit in_progress"]
  n_marketing_campaign_ops["Review-gated awareness campaign operations\nplanned · scaffold 15% · exit not_started"]
  n_marketing_awareness_intake_loop["Awareness-to-intake conversion loop\nin_progress · scaffold 40% · exit in_progress"]
  n_tech_roadmap_system -- canonical state --> n_tech_sentinel
  n_tech_live_data_foundation -- current indicators --> n_tech_lead_qualification
  n_tech_lead_qualification -- qualified evidence --> n_tech_investment_thesis
  n_tech_civic_directory -- verified actors --> n_tech_party_matching
  n_tech_investment_thesis -- opportunity thesis --> n_tech_party_matching
  n_tech_party_matching -- draft introductions --> n_tech_outreach_console
  n_tech_community_intake -- lived-experience evidence --> n_tech_lead_qualification
  n_tech_google_forms -- pilot responses --> n_tech_community_intake
  n_tech_google_forms -- signature intake --> n_tech_petition_workflow
  n_tech_qr_utm -- scan-to-form links --> n_tech_google_forms
  n_tech_generated_art -- reviewed creative --> n_marketing_campaign_ops
  n_tech_qr_utm -- attributable entry points --> n_marketing_awareness_intake_loop
  n_marketing_campaign_ops -- public awareness --> n_marketing_awareness_intake_loop
  n_marketing_awareness_intake_loop -- participation --> n_tech_community_intake
  n_marketing_awareness_intake_loop -- conversion events --> n_tech_campaign_analytics
  n_tech_campaign_analytics -- engagement feedback --> n_tech_lead_qualification
  n_tech_outreach_console -- approved outreach state --> n_tech_crm_sync
  n_tech_security_privacy -- consent and deliverability --> n_tech_outreach_console
  n_tech_security_privacy -- safe publication --> n_marketing_campaign_ops
  n_tech_sentinel -- consistency findings --> n_tech_security_privacy
  n_venture_discovery -- design-partner demand --> n_venture_paid_pilot
  n_venture_partnerships -- coalition capacity --> n_venture_paid_pilot
  n_venture_grant_alignment -- funding pathway --> n_venture_paid_pilot
  n_venture_paid_pilot -- willingness to pay --> n_venture_revenue_validation
  n_venture_paid_pilot -- pilot outcomes --> n_social_impact_measurement
  n_social_impact_measurement -- accountable results --> n_social_public_transparency
  n_tech_community_intake -- community-reported outcomes --> n_social_impact_measurement
  n_social_public_transparency -- public trust --> n_venture_partnerships
```

## Nodes by track

### Agentic Marketing

| Node | Kind | Status | Scaffold | Exit status | Horizon | Owner | Methodology |
|---|---|---:|---:|---:|---|---|---|
| QR code and UTM campaign link infrastructure (`tech-qr-utm`) | submodule | in_progress | 85% | in_progress | 0-30 days | growth-engineering | Generate per-geography QR codes that resolve to campaign landing pages or forms with UTM source, medium, campaign, geography and artifact identifiers. |
| Region-personalized generated art and flyer pipeline (`tech-generated-art`) | submodule | in_progress | 35% | in_progress | 31-90 days | growth-engineering | Generate culturally appropriate flyer/art variants from approved templates, local evidence and licensed image/model providers; store prompts, licenses and reviewer decisions. |
| Campaign response analytics and learning loop (`tech-campaign-analytics`) | submodule | in_progress | 35% | in_progress | 31-90 days | growth-engineering | Measure QR scans, form starts/completions, petition signatures, partner replies, meetings and conversions by geography and artifact without invasive tracking. |
| Review-gated awareness campaign operations (`marketing-campaign-ops`) | phase | planned | 15% | not_started | 31-90 days | growth-community | Use agents to segment audiences, draft art/copy, generate QR/UTM assets and recommend channels; humans approve every artifact, audience and publication. |
| Awareness-to-intake conversion loop (`marketing-awareness-intake-loop`) | workstream | in_progress | 40% | in_progress | 31-90 days | growth-community | Connect flyers, QR codes, landing pages, Google Forms/native forms, petitions and organizer signup into one measurable journey. |

### Data

| Node | Kind | Status | Scaffold | Exit status | Horizon | Owner | Methodology |
|---|---|---:|---:|---:|---|---|---|
| Live Snowflake data foundation (`tech-live-data-foundation`) | workstream | in_progress | 55% | blocked | 0-30 days | data-engineering | Move from frozen demo extract to reproducible RAW/STAGED/FEATURES/APP refresh with network-policy-compliant credentials and visible source lineage. |
| Civic institution, NGO and organizer directory (`tech-civic-directory`) | submodule | planned | 20% | not_started | 0-30 days | partnerships-data | Build a source-licensed, deduplicated directory of economic-development institutions, agencies, NGOs, food councils, community organizers and public contact channels. |

### Governance

| Node | Kind | Status | Scaffold | Exit status | Horizon | Owner | Methodology |
|---|---|---:|---:|---:|---|---|---|
| Security, privacy, consent and deliverability controls (`tech-security-privacy`) | workstream | planned | 10% | not_started | 0-30 days | governance-security | Implement least-privilege credentials, secrets handling, consent records, unsubscribe/opt-out, domain authentication, rate limits, retention rules and PII minimization. |
| Sentinel consistency and safety inspector (`tech-sentinel`) | workstream | in_progress | 45% | in_progress | 0-30 days | governance-security | Read-only inspection of roadmap state, evidence freshness, gate failures, unsafe fallback persistence, malformed graph edges and missing validation. |
| Public transparency and community representation (`social-public-transparency`) | workstream | in_progress | 35% | in_progress | 0-30 days | governance-community | Publish methodology, weights, source vintages, missingness, review gates, campaign provenance and correction channels in plain language. |

### Social Initiative

| Node | Kind | Status | Scaffold | Exit status | Horizon | Owner | Methodology |
|---|---|---:|---:|---:|---|---|---|
| Community intake and needs-reporting forms (`tech-community-intake`) | submodule | in_progress | 65% | in_progress | 0-30 days | community-product | Capture resident needs, local assets, organizer interest, business interest and problem reports through multilingual forms with clear consent and data-use notices. |
| Petition drafting, signature intake and review workflow (`tech-petition-workflow`) | submodule | in_progress | 35% | in_progress | 31-90 days | community-product | Draft evidence-bound petitions, collect signatures through consented forms, verify completeness and require human review before delivery to any public body. |
| Community outcome and impact measurement (`social-impact-measurement`) | workstream | planned | 5% | not_started | 91-180 days | impact-measurement | Track process, output and outcome indicators separately: engagement, partner formation, projects launched, investment secured, food-access changes and community-reported outcomes. |

### Technical

| Node | Kind | Status | Scaffold | Exit status | Horizon | Owner | Methodology |
|---|---|---:|---:|---:|---|---|---|
| Canonical smart roadmap system (`tech-roadmap-system`) | artifact | in_progress | 80% | in_progress | 0-30 days | product-engineering | Maintain one typed YAML source, validate edges, project Markdown/Mermaid, serve live state through the API, and inspect evidence drift read-only. |
| Lead qualification and opportunity scoring engine (`tech-lead-qualification`) | submodule | in_progress | 70% | in_progress | 0-30 days | product-engineering | Combine need, production opportunity, feasibility, partner coverage, estimated cost scenario and community readiness into explainable lead scores. |
| Evidence-bound local investment thesis generator (`tech-investment-thesis`) | submodule | in_progress | 55% | in_progress | 0-30 days | product-engineering | Generate intervention-specific thesis drafts only from deterministic evidence packs, cost assumptions and clearly labeled scenario ranges. |
| Party matching and connection workflow (`tech-party-matching`) | submodule | in_progress | 45% | in_progress | 31-90 days | product-engineering | Match each qualified lead to relevant agencies, NGOs, funders, community anchors and technical assistance providers using explicit match reasons. |
| Google Forms and Sheets pilot integration (`tech-google-forms`) | workstream | in_progress | 20% | in_progress | 0-30 days | product-engineering | Use Google Forms for fast pilots with a Google Sheets response sink or Forms API where appropriate; migrate high-volume or branded flows to native React forms later. |
| Outreach approval console (`tech-outreach-console`) | submodule | in_progress | 55% | in_progress | 31-90 days | product-engineering | Give operators a queue of drafted emails, introductions, petitions, flyers and follow-ups with approve/edit/reject actions and immutable audit history. |
| CRM and Snowflake synchronization (`tech-crm-sync`) | workstream | planned | 0% | not_started | 91-180 days | revenue-operations | Synchronize verified contacts, lead status, outreach state, form responses and campaign outcomes to a CRM and Snowflake mart without copying unnecessary personal data. |

### Venture

| Node | Kind | Status | Scaffold | Exit status | Horizon | Owner | Methodology |
|---|---|---:|---:|---:|---|---|---|
| Customer discovery and design-partner recruitment (`venture-discovery`) | workstream | planned | 10% | not_started | 0-30 days | venture-lead | Interview city/county planners, economic-development officials, food councils, nonprofits, organizers and funders around live planning or grant deadlines. |
| First paid community pilot (`venture-paid-pilot`) | phase | planned | 5% | not_started | 31-90 days | venture-lead | Sell a bounded 90-day pilot combining map intelligence, local evidence review, stakeholder workshops, outreach artifacts and impact measurement. |
| Grant and public-funding alignment (`venture-grant-alignment`) | workstream | planned | 20% | not_started | 31-90 days | venture-lead | Map pilot outputs to USDA NIFA Community Food Projects, AMS LFPP, local health/food-policy grants and economic-development programs with eligible partners. |
| Partnership and coalition development (`venture-partnerships`) | workstream | planned | 10% | not_started | 31-90 days | partnerships | Develop reciprocal relationships with agencies, food councils, universities, GIS/data partners, nonprofits, funders and community anchors. |
| Revenue model and procurement validation (`venture-revenue-validation`) | decision | planned | 10% | not_started | 91-180 days | venture-lead | Test paid pilots, implementation services, subscriptions, grant-funded deployments and later API licensing against cost-to-serve and procurement constraints. |

## Evidence

### Canonical smart roadmap system

- **Measured:** Canonical roadmap YAML and renderer validate the typed graph. ([evidence](../roadmap/nourishos-agentic-roadmap.yaml))
- **Measured:** FastAPI exposes live roadmap, readiness, activity and Sentinel endpoints. ([evidence](../backend/main.py))
- **Measured:** React smart-roadmap page renders interactive dependency flow, evidence, gates, Sentinel and activity composer. ([evidence](../frontend/src/components/RoadmapPage.tsx))
- **Measured:** API regression tests cover overlay progress, invalid metadata, unknown nodes, malformed activity, SQLite operational-store round trips and fail-closed unsupported database behavior. ([evidence](../tests/test_smart_roadmap_api.py))
- **Measured:** Generic SQL operational store persists canonical JSON payloads with indexed metadata for SQLite development/tests or PostgreSQL deployment while failing closed on errors. ([evidence](../app/services/operational_store.py))
- Exit: Renderer validates malformed nodes and edges in CI.
- Exit: Roadmap projection is linked from README and development plan.
- Exit: Sentinel report distinguishes scaffold evidence from validated outcomes.

### Live Snowflake data foundation

- **Measured:** Snowflake schemas and loader exist, but PAT authentication was blocked by network policy during hackathon validation. ([evidence](../sql/001_create_schemas.sql))
- **Measured:** Frozen extract contains 706 Miami-Dade tracts with seven populated derived layers. ([evidence](../data/processed/tract_scores.csv))
- Exit: Scheduled refresh loads current USDA, Census, CDC and FEMA inputs.
- Exit: GEOIDs remain strings and missingness is explicit.
- Exit: Live/demo mode is labeled in API and UI.

### Civic institution, NGO and organizer directory

- **Measured:** Hackathon build seeds example outreach targets, but they are demonstration data rather than a verified production directory. ([evidence](../app/services/outreach.py))
- Exit: Every record has source, license/terms, geography, role, contact channel, consent basis and last-verified date.
- Exit: Unverified contacts are never used for external outreach.

### Lead qualification and opportunity scoring engine

- **Measured:** MVP ranks economic-development leads from tract indicators and exposes top opportunities. ([evidence](https://github.com/Tnzr/nourishos/pull/3))
- **Measured:** Lead status events persist append-only workflow transitions for new, researching, qualified, contacted, partner_engaged and rejected states through SQL or the owner-only JSONL development fallback. ([evidence](../app/services/lead_status.py))
- **Measured:** React leads panel reads and writes shared server-side statuses with operator/token access controls, status counts, CSV export and latest-event context instead of browser-local storage. ([evidence](../frontend/src/components/LeadsPanel.tsx))
- **Measured:** Regression coverage verifies JSONL round trips, invalid statuses, SQLite persistence, bearer authentication and unsupported-scheme fail-closed behavior. ([evidence](../tests/test_lead_status_api.py))
- Exit: Score components and missing-data penalties are visible.
- Exit: Leads can be assigned statuses such as new, researching, qualified, contacted, partner engaged and rejected.
- Exit: No lead is represented as a guaranteed investment return.

### Evidence-bound local investment thesis generator

- **Measured:** MVP produces reviewable outreach packets and cost/need framing for selected leads. ([evidence](../app/services/outreach.py))
- Exit: Every numeric claim is traceable to the evidence pack or a labeled assumption.
- Exit: Benefit-cost language is scenario-based and reviewed before external use.

### Party matching and connection workflow

- **Projected:** Required to convert ranked opportunities into coordinated action rather than passive dashboards.
- **Measured:** Outreach packets now expose evidence-bound match reasons for seeded candidate parties while preserving verification-required demo-seed boundaries. ([evidence](../app/services/outreach.py))
- **Measured:** Append-only party connection events support operator-edited rationale, approve-for-contact, defer, reject and self-reported introduction workflow states through SQL or the owner-only JSONL development fallback. ([evidence](../app/services/party_connections.py))
- **Measured:** Outreach packet UI embeds target-specific rationale editing and explicit connection actions using the shared operator credential; no action sends contact automatically. ([evidence](../frontend/src/components/OutreachPacketView.tsx))
- **Measured:** Regression coverage verifies JSONL round trips, rationale/status independence, validation requirements, SQLite persistence, bearer authentication and unsupported-scheme fail-closed behavior. ([evidence](../tests/test_party_connections_api.py))
- Exit: Match rationale is explainable and editable.
- Exit: Suggested connections require operator approval before contact.
- Exit: Outcomes of introductions feed back into lead scoring.

### Community intake and needs-reporting forms

- **Projected:** Community intake is required to validate map-derived need with lived experience.
- **Measured:** Native intake API validates intake type, GEOID, language metadata, consent, contact permission and campaign provenance before append-only development persistence. ([evidence](../app/services/campaigns.py))
- **Measured:** React intake page collects resident, organizer, business, asset and problem reports with explicit consent and aggregate-only response counts. ([evidence](../frontend/src/components/CommunityIntakePage.tsx))
- **Measured:** Backend regression tests cover intake validation, isolated JSONL persistence, SQL operational-store round trips, contact-permission enforcement, private aggregate summaries and fail-closed unsupported database behavior. ([evidence](../tests/test_backend_api.py))
- **Measured:** React intake copy now switches English, Spanish and Haitian Creole form labels, consent, privacy and success text from typed localization tables with correctly scoped language metadata; native-speaker review remains a pilot gate. ([evidence](../frontend/src/components/intakeCopy.ts))
- Exit: Form schema supports intake type, geography, consent, contact permission and language.
- Exit: Responses are stored with provenance and review state.
- Exit: No sensitive personal data is collected unless strictly necessary.

### Google Forms and Sheets pilot integration

- **Estimated:** Google Forms is the fastest pilot path because form creation, sharing and response collection are already familiar to community partners.
- **Measured:** Campaign links support operator-configured prefilled Google Forms URL templates with dynamic GEOID and UTM placeholders while defaulting to the native intake until tested. ([evidence](../app/services/campaigns.py))
- **Measured:** Operations guide documents Google Forms setup, consent ownership, prefill placeholders and the no-auto-submit boundary; Sheets/Forms response synchronization remains future work. ([evidence](../docs/specs/community-intake-campaigns.md))
- Exit: QR codes open the correct form with UTM campaign metadata.
- Exit: Responses can be imported or synchronized without manual copy/paste.
- Exit: Consent checkboxes and response ownership are documented.
- Exit: NourishOS never auto-submits forms on behalf of residents.

### Petition drafting, signature intake and review workflow

- **Measured:** MVP generates petition drafts inside outreach packets but does not submit them. ([evidence](https://github.com/Tnzr/nourishos/pull/3))
- Exit: Petition text shows evidence, geography and requested action.
- Exit: Signature intake records consent and prevents duplicate obvious spam.
- Exit: Delivery is manually approved and audit logged.

### QR code and UTM campaign link infrastructure

- **Measured:** MVP flyer generation includes QR code imagery for outreach artifacts. ([evidence](../assets/screenshots/outreach_flyer_example.svg))
- **Measured:** Campaign API returns deterministic native and Google Forms targets with UTM metadata, public-base-url configuration, target-type labeling and human-readable fallback URLs. ([evidence](../app/services/campaigns.py))
- **Measured:** Flyer SVGs now print a human-readable native intake fallback beside QR codes, and regression tests verify UTM target construction. ([evidence](../tests/test_backend_api.py))
- **Measured:** QR codes now resolve through a server-generated scan redirect that records minimal privacy-preserving scan events before sending residents to the configured target. ([evidence](../app/services/campaigns.py))
- Exit: QR targets are configurable and testable before print.
- Exit: Scan events can be attributed without collecting unnecessary identity data.
- Exit: Printed artifacts include human-readable fallback URLs.

### Region-personalized generated art and flyer pipeline

- **Measured:** MVP generates personalized SVG flyers with region statistics and QR codes, but not model-generated artwork. ([evidence](../app/services/outreach.py))
- **Measured:** Flyer templates now render draft English, Spanish and Haitian Creole variants with localized evidence bullets, scenario labels, launch units, language-scoped SVG metadata and language-carrying QR/fallback links; native-speaker review remains required before print. ([evidence](../app/services/outreach.py))
- Exit: Art generation uses licensed providers and records provenance.
- Exit: Every public artifact passes human review.
- Exit: Text contrast, print size and accessibility checks pass.

### Outreach approval console

- **Measured:** API records append-only review decisions for packet, email, petition and flyer artifacts with validation, rate limits and operator-token protection when configured. ([evidence](../backend/main.py))
- **Measured:** SQL/JSONL review persistence stores actor, timestamp, artifact, action and notes without sending outreach or publishing artifacts. ([evidence](../app/services/outreach_review.py))
- **Measured:** Outreach packet UI embeds an approval console with artifact state chips, reviewer notes, token-aware reload and approve/request-changes/reject actions. ([evidence](../frontend/src/components/OutreachPacketView.tsx))
- **Measured:** Regression coverage verifies JSONL round trips, owner-only files, SQLite persistence, bearer authentication and fail-closed unsupported database schemes. ([evidence](../tests/test_outreach_review_api.py))
- **Measured:** Cross-geography review queue API aggregates ranked-lead artifact states into needs-changes, rejected, partial, unreviewed and manual-handoff queues with compact decision metadata and fail-closed error surfacing. ([evidence](../app/services/outreach_review.py))
- **Measured:** React review-queue view provides operator/token controls, filters, tract navigation and explicit approve/request-changes/reject actions across ranked leads without sending outreach. ([evidence](../frontend/src/components/ReviewQueuePage.tsx))
- **Measured:** Regression coverage verifies cross-geography queue statuses, malformed-store errors and SQL-backed operator authentication. ([evidence](../tests/test_outreach_review_queue.py))
- **Projected:** Edit-before-approval final-text snapshots, assignment/due dates, quiet-hours policies and production audit separation remain required before scaled outreach.
- Exit: External communications cannot be sent directly by an autonomous agent.
- Exit: Approval state, reviewer, timestamp and final text are auditable.
- Exit: Rate limits and quiet-hours policies are enforced.

### Campaign response analytics and learning loop

- **Projected:** Needed to learn which messages and channels produce legitimate community engagement.
- **Measured:** Campaign analytics aggregate scan events, attributed intake submissions and scan-to-intake conversion with small-cell suppression and no IP, user-agent or referrer collection. ([evidence](../app/services/campaigns.py))
- **Measured:** Scan events and intake submissions can round-trip through the SQL operational store without IP, user-agent or referrer fields while unsupported database configurations fail closed. ([evidence](../tests/test_backend_api.py))
- **Measured:** Outreach packets display scan, intake and conversion status beside review-gated artifacts. ([evidence](../frontend/src/components/OutreachPacketView.tsx))
- Exit: Metrics distinguish scans, submissions, verified signatures and human replies.
- Exit: Campaign reviews include adverse signals such as spam complaints or opt-outs.
- Exit: Learnings update lead and message prioritization.

### CRM and Snowflake synchronization

- **Estimated:** HubSpot or a nonprofit CRM is appropriate after pilot workflows are stable; CSV/Sheets are enough for the first controlled pilot.
- Exit: Sync direction and system of record are explicit per object.
- Exit: Personal data minimization and deletion workflows are implemented.
- Exit: Agents can read status but cannot alter commitments without review.

### Security, privacy, consent and deliverability controls

- **Measured:** Hackathon artifacts are review-only and no autonomous outreach is enabled. ([evidence](../docs/specs/data-contract.md))
- Exit: Threat model covers phishing, impersonation, spam, data leakage and petition abuse.
- Exit: Production sending requires authenticated domains and opt-out handling.
- Exit: Audit logs are restricted and tamper-evident.

### Sentinel consistency and safety inspector

- **Measured:** Backend Sentinel reports schema errors, missing measured evidence, unsafe fallback persistence and blocked readiness gates without mutating state. ([evidence](../app/services/roadmap.py))
- **Measured:** Sentinel findings are exposed through GET /api/roadmap/sentinel and the React inspector panel. ([evidence](../frontend/src/components/RoadmapPage.tsx))
- Exit: Sentinel reports critical, warning and info findings without mutating state.
- Exit: Completed nodes lacking measured evidence are flagged.
- Exit: Unsafe production fallbacks block readiness gates.

### Customer discovery and design-partner recruitment

- **Measured:** Business plan recommends partner-led discovery but no partner commitment is claimed. ([evidence](../docs/business-plan/nourishos-business-plan.md))
- Exit: At least 15 structured interviews are synthesized with consent.
- Exit: Two design partners agree to evaluate a scoped pilot.
- Exit: No partner names are publicized without written permission.

### First paid community pilot

- **Modeled:** Pilot shape follows the business plan's recommended government/nonprofit subscription plus implementation-services wedge. ([evidence](../docs/business-plan/nourishos-business-plan.md))
- Exit: Signed agreement defines scope, data responsibilities, fees, deliverables and success criteria.
- Exit: Pilot has one government or nonprofit buyer and one community partner.
- Exit: Renewal or expansion decision is evidence-based.

### Grant and public-funding alignment

- **Measured:** Business plan identifies relevant USDA program fit and funding ranges from cited public sources. ([evidence](../docs/business-plan/nourishos-business-plan.md))
- Exit: Grant calendar, eligibility, partner roles and required evidence are tracked.
- Exit: NourishOS outputs map to grant narrative, needs assessment and evaluation sections.
- Exit: Submission decisions are partner-led and human-approved.

### Partnership and coalition development

- **Projected:** NourishOS becomes useful when intelligence connects parties capable of acting.
- Exit: Partner records include capabilities, geographies, constraints and preferred coordination channel.
- Exit: Partnership asks are specific, evidence-linked and mutually beneficial.
- Exit: Community partners are compensated or otherwise fairly supported where feasible.

### Revenue model and procurement validation

- **Modeled:** Business plan recommends validating willingness to pay before publishing exact pricing. ([evidence](../docs/business-plan/nourishos-business-plan.md))
- Exit: Pricing is grounded in pilot cost-to-serve evidence.
- Exit: Procurement pathway and buyer budget owner are understood for at least one segment.
- Exit: Revenue claims remain absent until actual signed revenue exists.

### Community outcome and impact measurement

- **Projected:** Long-term legitimacy depends on measuring whether coordination produces community benefit.
- Exit: KPI dictionary distinguishes outputs from outcomes and avoids causal overclaiming.
- Exit: Community partners help define success measures.
- Exit: Public dashboards disclose uncertainty and missingness.

### Public transparency and community representation

- **Measured:** Hackathon UI exposes original indicators, derived scores, caveats and demo/fallback provenance. ([evidence](https://github.com/Tnzr/nourishos/pull/5))
- Exit: Residents can challenge or correct local evidence.
- Exit: Campaign materials identify NourishOS and review status.
- Exit: Community-facing language avoids deficit-only framing.

### Review-gated awareness campaign operations

- **Measured:** MVP demonstrates personalized flyer/QR artifact generation for one tract scenario. ([evidence](../assets/screenshots/outreach_flyer_browser.png))
- Exit: Campaign brief links objective, evidence, audience, geography, artifacts, forms, budget and owner.
- Exit: Generated art and copy pass human review and accessibility checks.
- Exit: Campaign performance and complaints are reviewed weekly.

### Awareness-to-intake conversion loop

- **Projected:** This loop converts awareness into structured participation rather than vanity impressions.
- **Measured:** Flyer QR codes now resolve to a configurable intake target carrying campaign metadata, while printed artifacts expose a human-readable fallback URL. ([evidence](../app/services/outreach.py))
- **Measured:** Outreach packets link directly to the native community intake and expose QR target type plus fallback URL for operator verification. ([evidence](../frontend/src/components/OutreachPacketView.tsx))
- **Measured:** Flyer QR scans, attributed intake submissions and conversion rates now form a measurable awareness-to-intake loop while suppressing small-cell community metadata. ([evidence](../docs/specs/community-intake-campaigns.md))
- **Measured:** Localized flyer QR and fallback links propagate English, Spanish or Haitian Creole into the native intake so scan language and form language stay aligned. ([evidence](../backend/main.py))
- Exit: Each artifact has exactly one primary call to action.
- Exit: Intake completion routes to a human-reviewed follow-up queue.
- Exit: Community members can opt out or request deletion.

## Readiness gates

| Gate | Status | Required evidence |
|---|---|---|
| pilot-launch | blocked | Live or explicitly frozen data mode documented<br>Pilot geography and partner roles agreed<br>Intake consent language reviewed<br>Sentinel has no critical findings |
| public-campaign | blocked | Human-approved creative and copy<br>QR targets tested<br>Forms ownership and consent verified<br>Opt-out and correction channels active |
| external-outreach | blocked | Verified contact directory<br>Outreach approval console active<br>Deliverability controls configured<br>Audit logging enabled |
| grant-submission | blocked | Eligible lead applicant confirms role<br>Evidence citations reviewed<br>Budget and evaluation plan approved by partners<br>No fabricated commitments or outcomes |

## Activity model

```yaml
operational_activity:
  storage: append_only_activity_events
  visibility: internal_operators
  examples:
  - lead_qualified
  - evidence_pack_generated
  - outreach_drafted
  - flyer_generated
  - qr_created
  - form_response_received
  - petition_reviewed
  - campaign_published
audit_log:
  storage: restricted_security_audit_events
  visibility: compliance_and_security_only
  examples:
  - external_message_approved
  - external_message_sent
  - petition_delivered
  - contact_record_exported
  - personal_data_accessed
  - partner_commitment_recorded
separation_rule: Operational progress may be visible to operators; security-sensitive
  audit history must not become broadly readable campaign data.
```
