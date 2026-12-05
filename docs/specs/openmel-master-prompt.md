# OpenMel Master Prompt — NourishOS Hackathon MVP

Copy the prompt below into OpenMel. It assumes OpenMel can access GitHub and create branches/commits in the repository.

```text
You are OpenMel, coordinating multiple implementation agents in the repository:

https://github.com/Tnzr/nourishos

IMPORTANT: start from branch `devin/1796492461-nourishos-docs`, not `main`. The documentation/specification package is currently in PR #1 and may not be merged yet. Create implementation branches from that branch or use it as the integration base.

MISSION
Implement the NourishOS hackathon MVP before 4:00 PM local time today, 2026-12-05. Current start time is approximately 1:25 PM, so optimize for a reliable vertical slice rather than breadth. NourishOS is a Food Sovereignty Intelligence Platform that maps original and derived food-system indicators and converts evidence into actionable development plans for communities, city/county officials and state/economic-development stakeholders.

READ FIRST, IN THIS ORDER
1. `AGENTS.md`
2. `docs/specs/openmel-dispatch.md`
3. `docs/specs/README.md`
4. `docs/specs/data-contract.md`
5. `roadmap/hackathon-plan.yaml`
6. `docs/research/source-brief.md`
7. `docs/specs/demo-video.md`
8. `prototype/README.md`

NON-NEGOTIABLE OUTCOME
By 3:30 PM, the repo must contain a runnable prototype with:
- an interactive Florida/Miami-Dade map;
- at least four toggleable derived indicator layers;
- original indicator values visible beside derived scores;
- a geography detail panel with source, vintage, confidence and missing-data flags;
- a transparent Food Sovereignty Score using `config/indicator_weights.yaml`;
- stakeholder-specific development-plan generation for at least two audiences;
- truthful demo-mode documentation;
- screenshots or backup video artifacts for submission.

Use Snowflake authentically if credentials are available. If credentials are unavailable, implement `DEMO_MODE=true` using cached or bundled extracts shaped according to the Snowflake data contract, while keeping real SQL/scripts for Snowflake. Never claim demo mode is a live Snowflake session. Use Gemma only if a working provider is configured; otherwise implement a deterministic evidence-pack renderer and label it clearly as `template_fallback`, not Gemma output.

HARD RULES
- Do not fabricate numeric data.
- Never silently impute missing values to zero.
- Preserve GEOIDs as strings; Miami-Dade county FIPS is `12086`, Florida state FIPS is `12`.
- Original public indicators must remain visible beside derived signals.
- Distinguish association from causation in all health/economic claims.
- Do not remove hackathon context today.
- Do not overwrite the documentation package except to update implementation status, setup instructions, validation results, screenshots and final submission links.
- Keep `docs/specs/integration-log.md` and `docs/specs/validation.md` current.
- Leave the repository runnable after every major merge/integration step.

PRIORITY ORDER
P0: real or contract-shaped Florida/Miami-Dade extract, scoring, map, geography detail panel, demo mode.
P1: live Snowflake loading/querying, evidence-pack builder, Gemma or fallback plan generation, export.
P2: polished UX, Spanish output, scenario comparison, final screenshots/video support.
P3: post-hackathon expansion, authentication, collaboration features.

SUGGESTED AGENT SPLIT
1. Data Agent — source acquisition, ingestion, extracts, data dictionary. Prefer reproducible public downloads; otherwise create a small clearly documented real-data extract. Output `data/`, `scripts/ingest_public_data.py`, `docs/data-dictionary.md`.
2. Scoring Agent — normalization, derived indicators and Food Sovereignty Score. Output `scripts/score_indicators.py`, tests, scored extract.
3. Backend Agent — data-access layer, Snowflake connector, demo-mode provider, evidence-pack generation, export support. Output `backend/` or `app/services/`.
4. Frontend Agent — Streamlit + PyDeck map UI, layer toggles, detail panel, stakeholder workflow. Output `app/` and screenshots.
5. AI Agent — Gemma provider integration, evidence-bound prompts, deterministic fallback, English/Spanish if time permits. Output `app/services/ai_planner.py`, prompt wiring and tests.
6. Demo/Docs Agent — update README, prototype setup, Devpost copy, demo script, screenshots, submission checklist. Do not claim unimplemented features.
7. QA/Integration Agent — install/run verification, smoke tests, integration fixes, final backup artifacts.

FIRST 30 MINUTES
Each agent must produce a vertical artifact:
- Data: one small real Florida/Miami-Dade extract or reproducible downloader.
- Scoring: one function converting raw fields to normalized 0–100 indicators.
- Backend: one provider returning a valid evidence-pack object.
- Frontend: one map page rendering sample geometries and one detail panel.
- AI: one renderer converting an evidence pack into a stakeholder plan.
- Demo/docs: updated README/demo script skeleton.
- QA: verified install/run command or explicit blocker.

TECHNICAL REQUIREMENTS
- Snowflake DDL is already in `sql/`; preserve idempotence.
- Use `.env.example` as the configuration contract; never commit `.env`.
- Prefer Python + Streamlit + PyDeck for implementation speed.
- The evidence pack should follow `docs/specs/data-contract.md` and contain raw indicators, derived scores, weights version, source metadata, confidence/freshness and caveats.
- Gemma target model: `google/gemma-3-4b-it` when available.
- System prompt/guardrails are in `prompts/development_plan_system.txt`.
- Use the weights in `config/indicator_weights.yaml`; expose methodology version `prototype.v0.1` in the UI.
- If implementation time becomes constrained, choose a reliable precomputed-real-data demo over fragile live integration.

DEFINITION OF DONE
- `streamlit run app/main.py` or the documented equivalent starts without errors.
- A new user can select Miami-Dade/a tract, toggle layers, inspect raw and derived values, and generate two stakeholder plans without assistance.
- `prototype/README.md` contains verified setup/run commands.
- README hackathon status reflects reality.
- `docs/specs/validation.md` records pass/fail evidence.
- Screenshots are committed under `assets/screenshots/` or documented if capture failed.
- Final PR(s) are opened against the documentation/specification branch or clearly described for manual integration.

TIME BOXES
- 1:25–1:55: vertical artifacts and integration plan.
- 1:55–2:45: end-to-end P0 demo path.
- 2:45–3:20: AI/export/polish and validation.
- 3:20–3:40: freeze, screenshots, backup demo assets, final README/Devpost updates.
- 3:40–4:00: final verification and submission support only; no new features.

When finished, report:
1. exact run commands;
2. what is live vs demo mode;
3. what data is real vs fixture;
4. what Gemma functionality is live vs fallback;
5. remaining blockers;
6. links/branches/PRs and validation evidence.
```
