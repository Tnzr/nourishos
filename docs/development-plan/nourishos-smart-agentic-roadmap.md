# NourishOS Smart Agentic Roadmap
*Post-hackathon plan for a Food Sovereignty Intelligence Platform*

Canonical machine-readable source: [`roadmap/nourishos-agentic-roadmap.yaml`](../../roadmap/nourishos-agentic-roadmap.yaml). Generated graph/table projection: [`roadmap/nourishos-agentic-roadmap.generated.md`](../../roadmap/nourishos-agentic-roadmap.generated.md). This narrative is an operator-facing projection; update the YAML first when roadmap structure changes. Interactive implementation and operating instructions: [`docs/specs/smart-roadmap-operations.md`](../specs/smart-roadmap-operations.md). The live app view is `/?view=roadmap`; it combines the canonical YAML with append-only operational activity at read time.

## 1. Executive summary

NourishOS converts food sovereignty intelligence into coordinated community action. The merged MVP already includes a React/TypeScript/MapLibre frontend, FastAPI backend, 706 Miami-Dade census tracts, seven transparent derived layers, an evidence panel, lead ranking, deterministic evidence packs, a local Gemma 3 1B IT path, a reviewable outreach packet, seeded targets, an investment thesis, a petition draft, a QR flyer, and a Snowflake demo/frozen-extract architecture. The post-hackathon roadmap moves the platform through four operating stages:

1. **Intelligence:** keep every tract, layer, lead, and claim traceable to evidence.
2. **Coordination:** qualify leads, bind theses to evidence, and match parties to needs and opportunities.
3. **Community action:** run human-approved outreach, forms, petitions, QR campaigns, and art campaigns.
4. **Measured outcomes:** instrument analytics, capture outcome feedback, and update playbooks without overstating causality.

Agentic assistance is bounded and reviewable. The system observes, prioritizes, drafts, and matches; humans approve external communications, petitions, commitments, and publication. Canonical YAML now defines 25 nodes across technical, venture, social initiative, agentic marketing, governance, and data tracks. That node map should act as the planning source of truth, not as evidence of shipped capability.

## 2. Architecture

```mermaid
flowchart LR
  A[Data Intelligence<br/>Snowflake demo / frozen extract<br/>706 Miami-Dade tracts<br/>7 transparent derived layers] --> B[Evidence Panel &<br/>Deterministic Evidence Packs]
  B --> C[Lead Qualification<br/>& Transparent Ranking]
  C --> D[Evidence-Bound<br/>Investment Thesis]
  D --> E[Party Matching]
  E --> F[Outreach Approval Console]
  F -->|Human-approved only| G[Forms, Petitions,<br/>QR & Art Campaigns]
  G --> H[Analytics &<br/>Outcome Measurement]
  H --> I[Outcome Feedback]
  I --> A
  C --> F
  B --> D
  F --> J[Consent, Review &<br/>Audit Records]
  J --> H
  G --> K[CRM / Snowflake Sync]
  K --> A
```

The architecture keeps evidence, review, action, and measurement distinct. The approval console is the control point: no external communication, petition publication, commitment, or public claim should bypass human review.

## 3. Operating thesis and non-negotiables

**Operating thesis:** NourishOS should make evidence, options, and next actions legible to organizers, analysts, funders, and community partners. Intelligence without coordination produces reports. Coordination without community action produces meetings. Action without measurement produces anecdotes. The platform’s value is the loop: evidence-backed prioritization, human-reviewed action, and outcome feedback that improves the next cycle.

**Non-negotiables:**

- **Evidence before narrative.** Every material claim should trace to a tract, layer, source, evidence pack, or reviewer-approved note.
- **Humans approve external action.** Outreach, petition publication, partnership or funding commitments, public dashboards, and campaign copy require named human approval.
- **No auto-submitting.** Forms, petitions, and outreach must not submit or publish on a user’s behalf without explicit action and consent.
- **Consent by default.** Collect only what is needed, state purpose and retention, provide withdrawal paths, and avoid purchased lists or scraped personal data.
- **Deterministic packs are authoritative.** The local Gemma 3 1B IT path can summarize and draft, but it must not invent facts or override evidence packs.
- **Label data state.** Demo/frozen-extract data must be visibly separated from live Snowflake data. Do not call a pipeline “live” until lineage, refresh, access, and quality checks are verified.
- **No fabricated traction, partners, funding, or causal ROI.** Report activity and outcomes separately; state what is observed, what is inferred, and what is unknown.
- **Audit separation.** Operational logs, analytics, consent records, and review decisions should be separated by purpose and access.
- **Canonical YAML discipline.** The 25-node map is the planning baseline; changes should be reviewed and versioned.

## 4. Roadmap at a glance

| Horizon | Technical | Venture | Social initiative | Agentic marketing | Governance/data |
|---|---|---|---|---|---|
| **0–30 days** | Stabilize MVP; document frozen vs live Snowflake; define civic directory schema; specify approval console | Discovery plan; pilot scope; grant-fit map; partnership prospect list | Community intake script; petition workflow draft; transparency outline | Google Forms + Sheets consent pilot; QR/UTM plan; no-auto-submit rules | Approval gates; consent copy; privacy/audit separation review |
| **31–90 days** | Lead qualification v1; evidence-bound thesis templates; party matching v1; analytics event model | 12–20 discovery conversations; paid pilot design; grant alignment | Intake pilot; petition review workflow; baseline impact indicators | Forms pilot live with consent; QR/UTM attribution; response sink | Reviewer roles; retention policy; deliverability rules; audit log spec |
| **91–180 days** | Outreach console alpha; CRM/Snowflake sync design; sync contracts; outcome loop | Pilot proposal; procurement readiness packet; revenue validation | Public transparency beta; community feedback loop | Alternative form evaluation; native React form requirements | Data processing terms; escalation path; publication checklist |
| **6–18 months** | Production hardening; native forms; CRM sync; outcome analytics | Paid pilot conversion; procurement pipeline; partnership agreements | Measured impact reporting; community-governed priorities | Native forms as default; campaign learning library | External audit readiness; role-based access; de-identification standards |

## 5. Technical track

**Live Snowflake hardening.** The MVP includes a Snowflake demo/frozen-extract architecture. The next step is to harden a live path without overclaiming it. Define schemas, tract joins, lineage, refresh cadence, row-count checks, null checks, access roles, and change management. Surface data state in the UI: demo, frozen extract, staged, or live. A live label should require verified refresh, quality checks, and documented ownership.

**Civic directory.** Build a civic directory for organizations, producers, agencies, community groups, and service areas. Fields should include source, verification date, contact role, consent status, preferred channel, service geography, and notes. Deduplicate records and record verification history. The directory should support matching, not mass contact.

**Lead qualification.** Preserve the existing transparent lead ranking and add evidence completeness, fit, readiness, capacity, and risk signals. Every ranking should expose why a lead is prioritized and what evidence is missing. Human override should be logged. Avoid opaque scoring that cannot be explained to a community partner.

**Evidence-bound thesis.** Convert the existing investment thesis into templates where each claim links to an evidence pack. Theses should distinguish observed data, inferred opportunity, assumptions, and open questions. Reviewers should sign off before a thesis is used externally or attached to a funding conversation.

**Matching.** Implement party matching between community needs, organizations, programs, resources, campaigns, and potential funders. Matching should explain the basis: geography, service overlap, stated priorities, capacity, and evidence. Matching is a recommendation, not a commitment.

**Outreach console.** The existing reviewable outreach packet is the seed. Build a console that shows the lead, evidence pack, draft message, consent status, channel, reviewer, approval state, and audit trail. Drafts may use the local Gemma path, but the console must block sending until a human approves. Support rejection reasons and revisions.

**Analytics.** Instrument the action funnel: page or map view, QR scan, form start, consent, form completion, petition step, outreach response, meeting, and follow-up. Separate activity metrics from outcome indicators. Analytics should not expose unnecessary personal data.

**CRM/Snowflake sync.** Design field mapping, consent flags, source attribution, deletion propagation, idempotency, and conflict handling. Sync should be observable and reversible. Do not sync personal data until purpose, retention, and access rules are agreed.

## 6. Venture track

**Discovery.** Run structured discovery with community-based organizations, producers, public agencies, funders, and civic technologists. Use a consistent script: current workflow, data gaps, decision bottlenecks, trust requirements, willingness to pilot, and procurement constraints. Discovery is not traction; report it as learning.

**Paid pilot.** Define a narrow paid pilot with clear scope, duration, success criteria, data-processing terms, and user responsibilities. Candidate scope could include evidence-pack production, lead prioritization, outreach review, or outcome reporting. Price should be tested, not assumed.

**Grant alignment.** Map the platform to relevant program priorities such as food sovereignty, civic technology, public health, climate resilience, and community data capacity. Prepare a grant-fit matrix and reusable narrative, but do not claim awards or endorsements.

**Partnerships.** Build partnership briefs for CBOs, faith organizations, schools, producers, municipal offices, and service providers. Distinguish prospects from committed partners. Use MOUs or pilot agreements where appropriate.

**Revenue validation.** Test willingness to pay for pilot services, sponsorship, custom evidence packs, and coordination support. Validate revenue hypotheses through conversations and proposals. Avoid causal ROI claims until measured.

**Procurement.** Prepare a readiness packet covering security, accessibility, data retention, privacy, hosting, support, and auditability. Procurement readiness is a product requirement, not a sales afterthought.

## 7. Social initiative track

**Community intake.** Create a short intake path for community priorities, food access concerns, producer needs, and campaign interests. Intake should include consent, contact preferences, and a clear explanation of how responses are used. Staff should be able to review and categorize submissions before they affect rankings.

**Petition workflow.** The MVP includes a petition draft. Build a workflow for drafting, evidence review, legal and communications review, publication approval, signature capture, and post-petition follow-up. Petitions should state sponsors, asks, data use, and withdrawal or correction paths.

**Public transparency.** Publish a transparency page explaining data sources, derived layers, limitations, review process, and how community input is used. Show data freshness and known gaps. Do not publish personal data or unverified claims.

**Impact measurement.** Define baseline indicators before campaigns: food access, participation, referrals, meetings, commitments, petition progress, and community-reported changes. Report activity and outcomes separately. Use qualitative evidence where quantitative attribution is not credible.

## 8. Agentic marketing and forms

**Google Forms pilot path.** For a fast, low-complexity pilot, use Google Forms with a Google Sheets response sink where policy and privacy allow. Use the Forms API where appropriate for programmatic form creation or prefilled links, and confirm current API constraints before relying on it. The pilot should capture consent, attribution, and minimal contact data.

**QR + UTM.** Generate QR codes per placement and campaign, with consistent UTM parameters. Track scans, form starts, completions, and petition steps by placement. Do not use QR codes to obscure data collection; pair them with plain-language consent.

**Current implementation milestone.** The prototype now implements deterministic per-tract campaign links, native or Google Forms QR targets, UTM propagation into the React intake submission, printed human-readable fallback URLs, consented native intake persistence, aggregate-only response counts and privacy-preserving scan-to-intake analytics draft Spanish/Haitian Creole intake copy, and localized English/Spanish/Haitian Creole QR flyer variants that carry language into native intake. Sheets synchronization, native-speaker localization review, deletion/retention workflows, reviewer queues and richer outcome analytics remain open hardening work; details are in [Community intake and campaign QR/UTM operations](../specs/community-intake-campaigns.md).

**Consent checkboxes.** Every form should have explicit consent language covering purpose, data use, retention, sharing, and withdrawal. Consent must be optional and unbundled from participation where possible. Minors and sensitive data require additional review.

**No auto-submitting.** Agents may draft messages, create review packets, and prepare form links, but must not submit forms, send outreach, publish petitions, or make commitments. Human approval is required for external action.

**Generated art pipeline.** Start with approved flyer templates rather than unconstrained image generation. For each geography, agents may assemble the evidence-backed headline, need/opportunity statistics, QR code, call to action, language, color palette and local visual motif. If model-generated artwork is added, store the provider, model, prompt, license/terms, generated assets, reviewer and rejection/approval decision. Every artifact must pass text-fit, contrast, print-size, accessibility, cultural-review and provenance checks before publication. Never use copyrighted local imagery or community-member likenesses without permission.

**Campaign integration flow.** The pilot journey should be: reviewer selects a qualified lead → system generates a campaign brief → approved flyer/art and copy are exported → QR code points to a Google Form or native form with UTM metadata → responses land in Sheets or the native intake store → staff review and categorize submissions → verified needs, organizer signups and petition signatures update the lead record → campaign analytics inform the next draft. Automation may prepare every step, but human operators decide what is published or delivered.

**Alternatives.** Evaluate Airtable, Typeform, and native React forms against privacy, consent, audit, accessibility, CRM/Snowflake sync, and cost. Google Forms is useful for pilots but limited for long-term auditability. **Recommendation:** move to native React forms long term for data control, consent enforcement, review logging, and integration with the outreach console and CRM/Snowflake sync.

## 9. Agent operating loop

1. **Observe:** ingest tract data, derived layers, civic directory records, form responses, petition activity, outreach outcomes, and community input.
2. **Prioritize:** rank leads and needs using transparent signals and evidence completeness.
3. **Draft:** use the local Gemma 3 1B IT path to draft summaries, outreach packets, and campaign copy from deterministic evidence packs.
4. **Match:** recommend parties, resources, programs, or campaigns with explainable rationale.
5. **Review:** route drafts and publication requests to the approval console with evidence, risks, and consent status.
6. **Act:** send, publish, or launch only after human approval, using approved channels and no auto-submission.
7. **Measure:** capture activity, responses, meetings, petition progress, and outcome indicators.
8. **Learn:** update scoring, templates, and playbooks; do not change evidence facts without a source and review.

## 10. Governance and safety

**Human approval gates.** External communications, petition publication, public dashboards, partnership or funding commitments, art campaign copy, and any claim about impact require named human approval. The approval record should include reviewer, timestamp, evidence version, and decision.

**Consent and deliverability.** Use opt-in contact capture, clear purpose statements, rate limits, suppression lists, and unsubscribe paths. Do not use purchased lists, scraped personal data, or deceptive outreach. Deliverability is a trust issue, not only a technical one.

**Privacy.** Minimize personal data, separate PII from analytics, restrict access by role, define retention, and support correction and deletion requests. De-identify data for public reporting. Do not train models on personal data without explicit approval and a lawful basis.

**Audit separation.** Keep operational logs, review decisions, consent records, and analytics in separate stores or access domains. Audit records should be append-only where feasible. Reviewers should not be able to silently alter prior approvals.

**Publication discipline.** Public pages should show data source, freshness, limitations, and contact paths. Distinguish agency data, derived layers, community input, and inferences. Correct errors visibly.

## 11. Milestones

**0–30 days**
- Freeze and validate the canonical 25-node YAML map.
- Document demo/frozen-extract Snowflake architecture and label data states in UI and docs.
- Define civic directory schema and verification process.
- Write approval console acceptance criteria and consent copy.
- Launch a Google Forms + Sheets consent pilot with no auto-submit.
- Baseline KPIs and run a privacy/audit separation review.

**31–90 days**
- Ship lead qualification v1 with explainable signals.
- Create evidence-bound thesis templates and reviewer sign-off.
- Build party matching v1 with rationale.
- Run 12–20 discovery conversations and draft a paid pilot scope.
- Publish transparency draft and petition workflow draft.
- Instrument QR/UTM, consent, form completion, and review events.

**91–180 days**
- Alpha outreach approval console.
- Design CRM/Snowflake sync with consent and deletion propagation.
- Evaluate Airtable, Typeform, and native React forms.
- Pilot petition workflow and public transparency beta.
- Prepare procurement readiness packet and grant-fit matrix.
- Produce first outcome report separating activity from measured change.

**6–18 months**
- Harden production operations, access control, and audit readiness.
- Move to native React forms as the default.
- Implement CRM/Snowflake sync and outcome analytics.
- Convert paid pilots where validated; do not assume conversion.
- Strengthen community governance and public reporting.
- Prepare for external review and procurement cycles.

## 12. KPIs and immediate next actions

**KPIs**
- Evidence-pack completeness: percentage of ranked leads with complete, versioned evidence.
- Approval discipline: percentage of external actions with recorded human approval.
- Review latency: median time from draft to approval or rejection.
- Consent capture: percentage of form and petition records with valid consent.
- Form completion and QR/UTM attribution coverage by placement.
- Outreach activity: responses, meetings, and follow-ups, reported without causal ROI claims.
- Petition workflow completion: draft, review, publication, and follow-up steps.
- CRM/Snowflake sync health: error rate, duplicate rate, and deletion propagation.
- Public transparency freshness: last verified data and review date.
- Outcome indicators: community-reported changes, referrals, participation, and commitments, reported separately from activity.

**Immediate next actions**
1. Freeze the canonical 25-node YAML map and assign owners.
2. Verify and label Snowflake demo/frozen versus live states.
3. Define civic directory fields and verification rules.
4. Write the approval console specification and audit fields.
5. Launch a consent-first Google Forms + Sheets pilot with QR/UTM.
6. Draft native React form requirements for long-term replacement.
7. Set baseline KPIs and a weekly operating review.
8. Complete privacy, deliverability, and audit separation review before any external campaign.