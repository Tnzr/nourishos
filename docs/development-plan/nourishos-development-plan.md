
## Implementation Pivot Addendum — 2026-12-05

The original hackathon plan selected Streamlit in Snowflake for implementation speed. During execution the product direction changed to a hosted-ready **React + TypeScript frontend with a Python FastAPI backend**. The verified implementation now uses:

- `frontend/` — React, TypeScript, Vite, MapLibre GL and Effect-style typed API service boundaries.
- `backend/main.py` — FastAPI summary, GeoJSON, geography evidence and deterministic plan endpoints.
- `app/` — Streamlit fallback/reference implementation only.

The Snowflake medallion architecture, evidence-pack contract, scoring methodology, validation gates and roadmap governance in this document remain authoritative. Streamlit-specific MVP deployment language should be read as the fallback path, not the primary product surface.

# NourishOS Development Plan: From Hackathon MVP to Policy-Grade Food Sovereignty Intelligence

**Version 1.0** · Prepared for OpenMel/multi-agent developers, hackathon judges, technical partners, and Bryan's venture team

This plan converts the NourishOS white paper (v1.0) and research source brief into an executable build sequence. It separates what must ship before the 4:00 p.m. hackathon submission from the hardening work that turns a transparent prototype into policy-grade infrastructure. It does not assert funding, traction, or partner commitments; every external dependency below is a target to be earned through executed agreements.

---

## 1. Purpose and Operating Thesis

NourishOS is a Food Sovereignty Intelligence Platform, not a chatbot. Its core asset is a trustworthy geospatial data model that turns fragmented federal food-system datasets into transparent indicators, intervention scenarios, and evidence-bound development plans for residents, community organizations, city and county officials, and state policymakers. The white paper's central claim governs every engineering decision: **derived indicators are the product, and the model belongs downstream of the data** (White Paper §7, §8).

Three outcomes anchor the roadmap, each drawn from the research brief: quality of life (reduced hunger, lower time and cost burden, stronger household stability), economic development (local food-business formation, supply-chain coordination, reduced spending leakage, better use of public land and incentives), and public ROI (avoided health-cost burden, better grant targeting, disaster resilience, accountable capital allocation). Each is framed as an associational, scenario-based signal—never a guaranteed return (White Paper §3.2, §6, §12).

The hackathon MVP demonstrates the full path on Florida and Miami-Dade County data while preserving a national architecture. Policy-grade means the same pipeline, with validated weights, published sensitivity analysis, audited AI outputs, and pilot evidence.

---

## 2. Product Scope

### 2.1 In scope

| Capability | MVP (today) | Pilot-ready (M0–6) | Policy-grade (M6–18) |
|---|---|---|---|
| Geography | Florida; Miami-Dade drill-down | Florida + one pilot county/metro | Multi-state, tract-level national |
| Data domains | ACS, USDA FARA/SRAM, Food Environment Atlas, CDC PLACES, FEMA NRI, SNAP retailers | Adds Map the Meal Gap, local assets, partner directory | Adds local land, food-hub, transit, and program participation data |
| Indicators | Eight signals from White Paper §4.2; five-dimension Food Sovereignty Score | Weight sensitivity, confidence flags, coverage audits | Empirically tested dimensionality and calibrated weights |
| AI | Gemma 3 4B IT, four audience narratives, numeric whitelist | Full guardrail suite, multilingual parity review, audit logs | Human-in-the-loop approval workflow, red-team regression suite |
| Outputs | Streamlit map, tract/county panel, Markdown plan, one-page proposal | PDF export, scenario comparison, grant evidence pack | Public comment, collaborative proposal workflow, API for agencies |
| Governance | Public aggregate data only; draft labeling | Data-use agreement, review rubric, use-policy statement | Public-records retention, redistribution controls, procurement exit plan |

### 2.2 Explicitly out of scope

No individual-level or identifiable data; no live SNAP/WIC eligibility determination; no causal health or ROI claims; no invented partner organizations; no claims of funding, pilots, or letters of commitment. The prototype uses public aggregate data only (White Paper §12, §13).

The audience-facing story is the research brief's framing: every county has food data, but it is fragmented across atlases, health systems, retailer registries, and hazard maps; NourishOS turns those sources into a living food-sovereignty map and an evidence-bound development-plan generator.

---

## 3. Architecture Decisions

Six decisions are binding for both the hackathon and the 18-month build.

| ADR | Decision | Rationale | Consequence |
|---|---|---|---|
| ADR-001 | Snowflake is the authoritative system of record | Native geospatial functions, Snowpark, Streamlit in Snowflake, Cortex Search (White Paper §7) | All scores reconstructable from warehouse tables; Gemma never holds state |
| ADR-002 | The evidence pack is deterministic code, not model output | Makes numeric validation tractable (White Paper §8) | `nourishos/evidence/builder.py` emits fixed JSON from SQL |
| ADR-003 | Streamlit in Snowflake for MVP; React/MapLibre only if a pilot requires it | Fastest path to a working map judges can operate | App code lives in `app/`, deployed as a Snowflake Streamlit object |
| ADR-004 | Gemma 3 4B IT behind an OpenAI-compatible endpoint, outside Snowflake | Open weights, low infrastructure cost, 140+ languages (White Paper §8) | `GEMMA_ENDPOINT` and `GEMMA_MODEL` are environment configuration |
| ADR-005 | RAW is immutable; weights are versioned | Any score can be rebuilt and contested (White Paper §5, §13) | Every ingest writes a new partition with source URL, timestamp, license |
| ADR-006 | Public aggregate data only in the prototype | Privacy and ethics (White Paper §12–13) | No household records, no re-identification risk surface |

![NourishOS system context showing public data sources, Snowflake schemas, the evidence pack builder, Gemma, the guardrail validator, and four audience outputs.](../../assets/diagrams/system-context.png)

*Figure 1. System context: authoritative data and deterministic evidence generation sit upstream of the language model, which never computes or retrieves facts.*

### Repository layout

```
nourishos/
  ingest/        acs.py  usda_fara.py  food_env_atlas.py  snap_retailers.py
                 places.py  fema_nri.py  mmg.py  registry.py
  scoring/       normalize.py  weights.py  composite.py  sensitivity.py
  evidence/      schema.py  builder.py  validator.py  prompts/
  ai/            gemma_client.py  guardrails.py  citation_check.py  audit.py
  export/        markdown.py  pdf.py  proposal.py
  api/           service.py  models.py
sql/
  raw/  staged/  features/  marts/  serving/
app/
  app.py  pages/1_Map.py  pages/2_Plan.py  components/map.py  components/detail.py
agents/
  manifest.yaml  data_agent.md  scoring_agent.md  evidence_agent.md  qa_agent.md
tests/
  unit/  contract/  integration/  golden/  redteam/
docs/
  data-dictionary.md  methodology.md  runbook.md  demo-script.md
scripts/
  bootstrap.sql  load_all.py  refresh.py  smoke_test.sh
```

The `agents/` directory maps OpenMel/multi-agent workstreams to the same modules: the data agent owns `nourishos/ingest`, the scoring agent owns `nourishos/scoring`, the evidence agent owns `nourishos/evidence` and `nourishos/ai`, and the QA agent owns `tests/`. `agents/manifest.yaml` declares task dependencies so the orchestrator cannot run the evidence agent before the scoring agent's contract tests pass.

---

## 4. Data and Lineage Workstream

The data workstream implements White Paper §4.1 and §7. Three schemas carry the load: `RAW`, `STAGED`, `FEATURES`, with application read views in `APP` and governance metadata in `META` downstream.

![Data pipeline from source retrieval through RAW landing, STAGED typing, FEATURES normalization, feature marts and application views.](../../assets/diagrams/data-pipeline.png)

*Figure 2. Data pipeline: each source lands immutably, is typed and GEOID-keyed in STAGED, and only then becomes a normalized feature.*

### Table contracts

| Table | Grain | Required columns | Test |
|---|---|---|---|
| `RAW.<SOURCE>_<VINTAGE>` | source row | `source_url, retrieved_at, license_note, payload_hash` | Hash uniqueness; append-only |
| `STAGED.INDICATOR_LONG` | GEOID × indicator × vintage | `geoid, geo_level, indicator_id, value, unit, source_id, vintage, confidence, license` | GEOID regex; non-null indicator_id; unit whitelist |
| `FEATURES.INDICATOR_NORMALIZED` | GEOID × indicator × comparison cohort | `raw_value, percentile_0_100, orientation, cohort_geoid, weights_version` | Percentile bounds 0–100; cohort coverage ≥ 95% |
| `FEATURES.GEO_SIGNAL` | GEOID × signal | `signal_id, score_0_100, components_json, weights_version, computed_at, freshness_days` | Weights version exists; components sum correctly |
| `APP.GEO_PROFILE_V1` | GEOID | join of signals, raw indicators, confidence | Row count matches FEATURES.GEO_SIGNAL |

`STAGED.INDICATOR_LONG` is the integration contract. Every new source must emit this shape through `nourishos/ingest/registry.py`, which registers source ID, native geography, vintage, license, and refresh cadence. The data dictionary in `docs/data-dictionary.md` is generated from the registry—not hand-maintained.

![Snowflake lineage from source files through RAW, STAGED, FEATURES, APP, and META governance with weights versions attached.](../../assets/diagrams/snowflake-lineage.png)

*Figure 3. Lineage: every derived score traces to a weights version and an immutable RAW partition.*

### Integration sequencing

1. ACS 5-year tract and county tables (`acs.py`) — demographic base.
2. CDC PLACES tract data (`places.py`) — health burden.
3. SNAP retailer feature layer (`snap_retailers.py`) — store points.
4. USDA FARA/SRAM (`usda_fara.py`) — access measures.
5. Food Environment Atlas (`food_env_atlas.py`) — county context.
6. FEMA NRI (`fema_nri.py`) — hazard exposure.
7. Map the Meal Gap (`mmg.py`) — food insecurity and meal cost (pilot-ready, not required for the 3-hour demo).

Each loader writes to RAW and STAGED in one transaction, then calls `scripts/refresh.py --validate` to run coverage and reconciliation checks against published national benchmarks.

---

## 5. Indicator and Scoring Workstream

The indicator framework implements White Paper §4 and §5. Eight signals are exposed: Food Access Gap Index, Food Sovereignty Score, Nutrition–Health Burden, Economic Leakage/Local Capture Opportunity, Production Opportunity Index, Food System Resilience Index, Intervention Priority Score, and Public ROI Signal.

![Indicator framework showing six input domains feeding eight derived signals and four audience views.](../../assets/diagrams/indicator-framework.png)

*Figure 4. Indicator framework: six domains, eight signals, and the audience views each signal supports.*

### Scoring method

`nourishos/scoring/normalize.py` converts each input to a 0–100 percentile **within the selected comparison geography** (tracts within a county, counties within a state), then orients it so higher means greater need or greater capacity per subscore. `weights.py` stores named weight sets in `META.WEIGHTS_REGISTRY`:

- `food_sovereignty_v1.0.0`: access 25%, affordability/economic need 20%, health burden 20%, production opportunity 15%, distribution/infrastructure 10%, resilience 10%.
- `intervention_priority_v1.0.0`: need 40%, feasibility 25%, impact 20%, equity 15%.

`composite.py` computes weighted scores and writes component subscores to `components_json`. `sensitivity.py` perturbs each weight by ±5 and ±10 percentage points, recomputes ranks, and flags any geography whose rank shifts by more than 10 positions as `rank_stability = "sensitive"`.

![Scoring pipeline from raw indicators to orientation, percentile normalization, weighted composite, sensitivity flag, and confidence labeling.](../../assets/diagrams/scoring-pipeline.png)

*Figure 5. Scoring pipeline: normalization, weighting, sensitivity, and confidence flags are separate, testable steps.*

The composite never travels alone. `APP.GEO_PROFILE_V1` always returns raw indicators, subscores, weights version, data-freshness days, and confidence flags together. The methodology note in `docs/methodology.md` is generated from the weights registry and published with every export, satisfying the White Paper's inspectability requirement (§5, §13).

---

## 6. AI and Evidence Workstream

The AI workstream implements White Paper §8. The evidence pack is produced by `nourishos/evidence/builder.py` from SQL—not by a model—and validated against `evidence_pack/v1`. The numeric values in the following schema illustration are structural examples only, not observed data.

```json
{
  "schema_version": "evidence_pack/v1",
  "geography": {"geoid": "12086", "level": "county", "name": "Miami-Dade County, FL"},
  "generated_at": "2026-01-01T12:00:00Z",
  "audience": "city_county",
  "language": "en",
  "indicators": [
    {"id": "access.grocery_distance_m", "value": 2.4, "unit": "mi",
     "source": "USDA FARA/SRAM", "vintage": "2025", "confidence": "high"}
  ],
  "scores": {
    "food_sovereignty": {"value": 38.2, "percentile": 12,
      "components": {"access": 22.1, "affordability": 41.0},
      "weights_version": "food_sovereignty_v1.0.0",
      "sensitivity": {"rank_stability": "stable"}}
  },
  "interventions": [],
  "assumptions": [],
  "citations": []
}
```

`nourishos/ai/gemma_client.py` calls the configured endpoint with `GEMMA_MODEL=gemma-3-4b-it` and a prompt from `nourishos/evidence/prompts/{audience}.{language}.md`. Four audience prompts are required: `resident`, `community_org`, `city_county`, `state_econ`. Spanish prompts are required for the demo; additional languages follow the language mix of the selected geography.

![Evidence AI loop from deterministic evidence pack through Gemma generation, numeric whitelist, citation check, prohibited-claim check, and human review.](../../assets/diagrams/evidence-ai-loop.png)

*Figure 6. Evidence AI loop: generation is rejected and retried when any numeric token or citation fails validation.*

### Guardrail order

`nourishos/ai/guardrails.py` runs checks in this sequence, matching White Paper §8:

1. **Numeric whitelist.** Extract every numeric token; reject if absent from the evidence pack.
2. **Citation resolution.** Require inline field references; reject unresolvable references.
3. **Prohibited constructions.** Reject causal health-cost claims, definitive ROI statements, and deficit framing.
4. **Uncertainty statements.** Require low-confidence or stale inputs to be described as such.
5. **Human review.** Mark output `status: draft` until a named reviewer approves.
6. **Audit logging.** Persist prompt, evidence pack, model version, output, and validation result to `META.AI_AUDIT_LOG`.

`nourishos/ai/audit.py` writes the audit record; `tests/redteam/` holds prompts designed to induce invented partners, unsupported ROI, and causal health claims.

---

## 7. Frontend and User Journey

The MVP is a Streamlit in Snowflake application (`app/app.py`) with a Florida map, geography selector, layer toggles for Food Access Gap, Nutrition–Health Burden, Production Opportunity, and Resilience, and a tract/county detail panel.

![User journey from resident, community organization, city/county planner, and state analyst through map selection, evidence view, plan generation, and export.](../../assets/diagrams/user-journey.png)

*Figure 7. User journey: four audiences share one evidence model but receive different narratives and exports.*

`app/components/detail.py` renders raw indicators beside normalized scores with source, vintage, and confidence. `app/components/map.py` uses Snowflake geospatial output; no client-side data duplication. `pages/2_Plan.py` exposes audience and language selectors, calls the plan service, displays the draft with validation status, and enables Markdown and one-page proposal export through `nourishos/export/`.

The resident workflow must produce English and Spanish summaries; the city/county workflow must produce a phased plan with prioritized locations, stakeholders, metrics, and sequencing (White Paper §9). Deficit framing is blocked at the prompt and validator layers, and the UI labels every score with its weights version.

---

## 8. Backend Interfaces and Data Contracts

Two interfaces are sufficient for the MVP and stable through the pilot.

| Interface | Request | Response | Validation |
|---|---|---|---|
| `GET /geo/{geoid}/profile` | GEOID, optional `cohort` | `GeoProfileV1` (indicators, scores, confidence, freshness) | 404 if GEOID absent; 422 if cohort invalid |
| `POST /plan` | `{geoid, audience, language, scenario_id?}` | `PlanResponseV1` (`markdown`, `citations`, `validation_status`, `audit_id`) | 400 on unsupported audience; 409 if evidence pack incomplete |

`nourishos/api/models.py` defines Pydantic models for both contracts. `nourishos/api/service.py` exposes them via FastAPI for local development; in Snowflake, the same functions are called from Streamlit and from a Snowpark Python stored procedure. `GET /health` returns schema versions, weights versions, and last refresh timestamp.

Scenario comparison uses `scenario_id` values from `META.SCENARIO_REGISTRY` (`mobile_market`, `community_garden`, `hydroponic_greenhouse`, `snap_incentive`, `food_hub`, `transit_improvement`). Scenario parameters are user-adjustable and always labeled as assumptions (White Paper §6, §12).

---

## 9. Documentation and QA Workstreams

Documentation is a ship-blocking deliverable, not an afterthought. `docs/runbook.md` must let a judge clone the repository, set four environment variables, run `scripts/bootstrap.sql`, `python scripts/load_all.py --state FL`, and launch the app without asking a question. `docs/methodology.md` publishes weights, formulas, sensitivity method, and limitations. `docs/data-dictionary.md` is generated from the ingest registry.

QA is layered:

- **Unit tests** (`tests/unit/`): percentile bounds, weight sums, orientation logic, numeric token extraction.
- **Contract tests** (`tests/contract/`): `STAGED.INDICATOR_LONG` schema, `GeoProfileV1` and `PlanResponseV1` serialization, evidence pack schema.
- **Integration tests** (`tests/integration/`): load a Florida fixture, compute scores for three counties, assert reproducible outputs against `tests/golden/`.
- **Golden tests** (`tests/golden/`): known GEOIDs with expected score ranges; any drift requires a weights-version bump.
- **Red-team tests** (`tests/redteam/`): injected unsupported figures, invented partners, causal health claims, deficit language.

The release gate is explicit: `pytest -m "not integration"` passes in CI, `pytest -m integration` passes against the Snowflake dev database, and the numeric whitelist rejects 100% of injected unsupported figures (White Paper §10). CI runs through GitHub Actions with the Snowflake CLI; credentials are repository secrets, never committed.

---

## 10. Phase Plan and Ownership

Owners are roles, not named commitments. The venture lead (Bryan's team) owns product-direction sign-off at each exit gate; technical partners review architecture and validation, not delivery.

| Phase | Owner | Key deliverables | Dependencies | Exit criteria |
|---|---|---|---|---|
| **P0 — Hackathon freeze** (today, before 4:00 p.m.) | Product Lead + Frontend Lead | Working Streamlit map, four layers, one priority tract, city plan + Spanish resident summary, one-page export, demo video | Florida subset loaded; Gemma endpoint reachable | Demo runs end-to-end twice without manual SQL |
| **P1 — Data foundation hardening** (W1–4) | Data Lead | Immutable RAW partitions, vintage registry, coverage audit, reconciliation to national benchmarks | Snowflake dev/prod accounts; source licenses reviewed | Every table reproducible from a documented script; coverage ≥ 95% for core indicators |
| **P2 — Scoring v1.1** (W3–8) | Scoring Lead | Weight registry, sensitivity analysis, confidence flags, methodology doc | P1 normalized features | Weights sum to 1.0; sensitivity flags published; golden tests stable |
| **P3 — Evidence and AI guardrails** (W4–10) | AI Lead | Four audience prompts, validator suite, audit log, multilingual parity review | P2 scores; Gemma endpoint SLA | Whitelist rejects 100% of injected figures; citation resolution ≥ 98% on golden set |
| **P4 — Pilot-ready application** (W6–14) | Frontend Lead + Platform Lead | Scenario comparison, PDF export, partner directory schema, role-based access | P2, P3; data-use agreement for pilot geography | A planner completes "where is need highest and what should we do first?" unaided |
| **P5 — Pilot operation** (M4–9) | Product Lead + QA Lead | Quarterly refresh, usage metrics, plan-adoption tracking, review rubric | Executed pilot agreement; local asset data | Documented decision uptake in at least one planning process |
| **P6 — Validation and policy-grade v1** (M9–18) | Validation Lead + AI Lead | Face validity review, convergent validity against Map the Meal Gap and PLACES, dimensionality testing, red-team regression | P5 pilot data; independent reviewers | Published validation report; weights calibrated or explicitly retained with rationale |

---

## 11. Hackathon 3-Hour Critical Path (Today, Before 4:00 p.m.)

The critical path is the shortest sequence that produces a defensible two-minute demo. Everything else is deferred. Times are T-minus from the submission cutoff.

| Window | Task | Owner | Done when |
|---|---|---|---|
| T-180 to T-150 | Freeze scope: Miami-Dade county plus three tracts; four layers; two narratives; one export | Product Lead | Scope written in `docs/demo-script.md`; no new features admitted |
| T-150 to T-105 | Create `RAW`, `STAGED`, `FEATURES`, `APP`, `META`; load ACS, PLACES, SNAP retailers, FARA/SRAM for Florida | Data Lead | `SELECT count(*)` returns expected row counts; GEOID coverage check passes |
| T-105 to T-75 | Compute Access Gap, Nutrition–Health Burden, Production Opportunity, Resilience, Food Sovereignty Score with `food_sovereignty_v1.0.0` | Scoring Lead | Three tracts return scores; components visible |
| T-75 to T-50 | Build Streamlit map, layer toggles, detail panel with raw-beside-derived table | Frontend Lead | A judge can select a tract and see evidence without assistance |
| T-50 to T-30 | Build evidence pack for selected tract; call Gemma; render city plan and Spanish resident summary | AI Lead | Numeric whitelist passes; no unsupported figures |
| T-30 to T-15 | Export one-page Markdown proposal; verify citations | Platform Lead | Export opens cleanly; every number traces to the evidence pack |
| T-15 to T-0 | Rehearse demo twice; record 2-minute video; submit | Product Lead | Two clean runs; video uploaded; repository README points to runbook |

**Deferred to post-hackathon:** PDF rendering, scenario comparison UI, full sensitivity analysis, Map the Meal Gap ingestion, partner directory, authentication, audit-log UI, and all validation work. The demo intentionally shows the *path*, not the finished platform.

If a dependency fails, the fallback is explicit: if the Gemma endpoint is unavailable, `gemma_client.py` returns a deterministic template populated only from the evidence pack, labeled `generation_mode: template_fallback`. The demo still shows evidence-bound output; the AI claim is deferred, not faked.

---

## 12. Demo Video Production

The two-minute video follows the research brief's demo path: open the Florida/Miami-Dade map, toggle four layers, select a high-priority tract, show original indicators beside derived scores, generate the city-official plan, show the Spanish resident summary, and export a one-page proposal.

Production rules: record at 1080p with a clean browser profile; pre-load all data so no spinner exceeds two seconds; narration states that the composite is a prototype and that ROI is scenario-based; captions name the sources and vintages on screen. `docs/demo-script.md` contains the shot list and narration. The video must not claim partner commitments, funding, or causal health savings. A backup recording is made before submission in case the live demo environment changes.

---

## 13. Post-Hackathon 18-Month Roadmap

![Eighteen-month implementation roadmap from hackathon MVP through hardening, pilot readiness, pilot operation, validation, and policy-grade v1.](../../assets/diagrams/implementation-roadmap.png)

*Figure 8. Roadmap: each phase closes only when its exit criteria and validation gates are met.*

| Months | Theme | Primary work | Gate |
|---|---|---|---|
| M0–1 | Hackathon to hardened prototype | P1 data foundation, CI, runbook, license review | Reproducible build from clean account |
| M1–3 | Transparent scoring | P2 weights registry, sensitivity, confidence flags, methodology publication | Sensitivity report published; golden tests stable |
| M3–6 | Evidence-bound AI | P3 guardrails, audit log, multilingual parity, red-team suite | 100% rejection of injected unsupported figures on regression set |
| M6–9 | Pilot readiness | P4 scenario comparison, PDF export, role-based access, partner directory schema | Pilot geography can run a planning cycle |
| M9–12 | Pilot operation | P5 quarterly refresh, usage metrics, plan-adoption tracking | Documented decision uptake |
| M12–15 | Validation | Face, convergent, and dimensionality testing; independent review | Validation report published |
| M15–18 | Policy-grade v1 | Calibrated or explicitly retained weights, public comment workflow, API for agencies | Policy-grade release with published limitations |

The roadmap deliberately sequences **validation before scale**. The White Paper is explicit that the v1 weights are judgment-based and that different defensible weights produce different rankings (§5, §12); scaling before sensitivity and convergent validity are published would convert a transparent prototype into an opaque product.

Deployment architecture supports this sequence. The Snowflake trial account hosts `NOURISHOS_DEV` and `NOURISHOS_PROD` databases; Streamlit in Snowflake serves the app; Gemma runs behind an endpoint configured per environment. CI deploys SQL migrations and runs contract tests before promoting to production.

![Deployment architecture showing browser client, application services, Snowflake schemas, cached demo extract, and external Gemma endpoint.](../../assets/diagrams/deployment-architecture.png)

*Figure 9. Deployment: infrastructure is deliberately minimal—Snowflake for state, an external endpoint for inference, and CI for reproducible promotion.*

---

## 14. Validation and Evaluation

Validation implements White Paper §11 and is a first-class workstream, not a postscript.

![Validation loop connecting data reconciliation, face validity, sensitivity analysis, convergent validity, dimensionality testing, and AI evaluation.](../../assets/diagrams/validation-loop.png)

*Figure 10. Validation loop: each test feeds back into weights, prompts, or data coverage before the next release.*

- **Data validation:** reconcile ingested totals to published national and state benchmarks; GEOID integrity tests; coverage audits reporting the share of tracts with complete inputs per indicator; mandatory vintage registry.
- **Index validation:** face validity sessions with planners, public health staff, and community organizations; systematic weight perturbation with rank-stability reporting; convergent validity against Map the Meal Gap county estimates and CDC PLACES outcomes, expecting partial correlation; principal component and factor analysis to test whether the six dimensions are empirically separable.
- **AI evaluation:** held-out geographies with known answers; numeric fidelity, citation resolution, and prohibited-claim rates; human rubric scoring for usefulness, clarity, tone, and deficit framing; red-team prompts; native-speaker review of multilingual outputs.
- **Pilot evaluation:** pre/post comparison with matched comparison geographies, not before-and-after claims. Process metrics include plan adoption, grant applications submitted and funded, interventions sited, and partner coordination frequency. Health and economic outcomes are long-horizon and reported with attribution caveats.

---

## 15. Security, Privacy, and Governance

The prototype ingests only public aggregate data. No household-level records, no re-identification surface, no individual eligibility decisions (White Paper §12). Snowflake role-based access control defines `NOURISHOS_ADMIN`, `NOURISHOS_ENGINEER`, `NOURISHOS_ANALYST`, and `NOURISHOS_VIEWER`; least privilege applies, and production credentials are rotated through repository secrets.

Governance is a flow, not a policy document.

![Governance flow from data licensing and ingest approval through scoring publication, AI draft generation, named human approval, export, and audit retention.](../../assets/diagrams/governance-flow.png)

*Figure 11. Governance flow: no generated plan reaches the public without a named human approver and a retained audit record.*

Controls include: source attribution and license notes carried in RAW and surfaced in exports; published weights and formulas; draft labeling on every AI output; named human approval before public release; audit logs retaining prompt, evidence pack, model version, output, and validation result; multilingual parity checks by qualified reviewers; and a use-policy statement prohibiting lending, insurance, or policing applications of neighborhood scores (White Paper §13). A platform intended for public planning must also avoid vendor lock-in: open-weight models, documented schemas, and exportable data ensure a jurisdiction can leave with its analytical assets intact.

---

## 16. Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Vintage heterogeneity across sources | High | Medium | Vintage registry; freshness flags in every score and export (White Paper §12) |
| Composite hides uncertainty | High | High | Components always published; sensitivity analysis mandatory; no score travels alone |
| Gemma invents numbers or partners | Medium | High | Numeric whitelist; citation resolution; red-team regression; human review |
| Overclaimed ROI or causal health benefit | Medium | High | Prohibited-construction checks; scenario labels; associational language only |
| Deficit framing of neighborhoods | Medium | Medium | Style guide; validator blocklist; community review before public release |
| Snowflake cost overrun in pilot | Low | Medium | Consumption monitoring; trial account for demo; query budgets in `APP` |
| Data license restricts redistribution | Medium | Medium | License notes in RAW; export review; no redistribution without terms |
| Demo failure on hackathon day | Medium | High | Template fallback; pre-loaded data; two rehearsals; backup recording |

---

## 17. Acceptance Criteria Summary

The MVP is accepted when a judge can open the app, toggle four layers, select a Miami-Dade tract, see raw indicators beside derived scores with source and vintage, generate a city-official plan and a Spanish resident summary, and export a one-page proposal—without manual SQL or developer assistance.

The pilot-ready release is accepted when: every table is reproducible from a documented script; weights and sensitivity are published; the numeric whitelist rejects 100% of injected unsupported figures; citation resolution on the golden set is at least 98%; a planner can answer "where is need highest and what should we do first?" unaided; and every AI output carries a draft label and an audit ID.

Policy-grade v1 is accepted when validation results are published, weights are either calibrated or explicitly retained with rationale, a named human approval workflow is operating, and at least one pilot planning process has documented decision uptake.

---

## 18. Immediate Next Actions

Before 4:00 p.m.: freeze scope, load the Florida subset, compute the five demo signals, ship the Streamlit map and detail panel, generate the two narratives, export the one-page proposal, record the two-minute video, and submit.

After submission: open P1 with a clean-account reproducibility test, publish the first methodology note, and schedule the face-validity session that begins the validation loop. The platform's credibility depends less on the elegance of its model than on whether a community can interrogate it—and whether a planner can defend it.
