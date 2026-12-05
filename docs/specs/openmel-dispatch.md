# OpenMel / Multi-Agent Dispatch Brief

Use this as the coordination brief for OpenMel or another multi-agent coding system. The copy-paste delegation prompt is in [`openmel-master-prompt.md`](openmel-master-prompt.md).

## Mission

Implement the NourishOS hackathon MVP in this repository before 4:00 PM local time today. Read `AGENTS.md`, `docs/research/source-brief.md`, `docs/specs/README.md`, `docs/specs/data-contract.md`, and `roadmap/hackathon-plan.yaml` first.

## Priority order

1. Create a working end-to-end demo path.
2. Use Snowflake authentically for schema, loading and feature marts.
3. Show map visualizations of original and derived indicators.
4. Generate evidence-bound stakeholder plans using Gemma where credentials permit.
5. Document fallback/demo mode honestly.
6. Polish only after the core workflow runs.

## Suggested agent workstreams

### Data Agent

Owns source acquisition, ingestion scripts, raw/staged Snowflake tables, data dictionary and sample extracts. Must not fabricate data. Output: `data/`, `sql/`, `scripts/ingest_*`, `docs/data-dictionary.md`.

### Scoring Agent

Owns normalization, derived indicators, Food Sovereignty Score, sensitivity/weight configuration and validation tests. Output: `scripts/score_indicators.py`, `config/indicator_weights.yaml`, tests.

### Backend Agent

Owns API/data-access layer, Snowflake connector, cached demo mode, evidence-pack generation and export endpoints. Output: `app/backend/` or `backend/`, `.env.example`, tests.

### Frontend Agent

Owns the map-first user experience, layer toggles, geography detail panel, stakeholder selector, generated-plan view and export controls. Prefer Streamlit + PyDeck for speed unless an existing frontend scaffold emerges. Output: `app/`, screenshots.

### AI Agent

Owns Gemma integration, prompts, structured JSON evidence pack schema, hallucination guardrails, English/Spanish output and deterministic fallback renderer. Output: `app/services/ai_planner.py`, prompt files, tests.

### Demo/Docs Agent

Owns README transformation, prototype setup, Devpost copy, presentation deck, demo script, screenshots and final submission checklist. Must coordinate with all agents and avoid claiming unimplemented features.

### QA/Integration Agent

Owns environment setup, end-to-end run, lint/smoke tests, demo backup artifacts, issue triage and release pruning. May merge small integration fixes directly after verification.

## Coordination contract

- Work in small branches/PRs or clearly separated directories if direct collaboration is unavoidable.
- Do not overwrite another agent's files without reading the workstream ownership list.
- Keep a shared `docs/specs/integration-log.md` updated with what is complete, blocked or mock-only.
- If Snowflake credentials are unavailable, implement and document `DEMO_MODE=true` using frozen extracts while preserving real Snowflake scripts.
- If Gemma credentials are unavailable, implement deterministic evidence rendering and document the exact environment variables needed for Gemma.
- Never leave the repository in a non-running state at the end of a work session.

## First 30 minutes

Each agent must produce a minimal vertical artifact:

- Data: one small real Florida/Miami-Dade extract or reproducible downloader.
- Scoring: one function converting raw fields to 0-100 normalized indicators.
- Backend: one endpoint or data provider returning a geography evidence pack.
- Frontend: one map page rendering sample geometries and one detail panel.
- AI: one prompt/renderer converting an evidence pack into a stakeholder plan.
- Demo/docs: updated README outline and demo script skeleton.
- QA: install/run instructions verified or documented blockers.
