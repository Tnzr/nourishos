# AGENTS.md — NourishOS Hackathon Operating Context

## Immediate mission

Build **NourishOS — Food Sovereignty Intelligence Platform** for today's Social Innovation / Impact hackathon submission.

**Hard deadline:** 4:00 PM local time today, 2026-12-05. At session start there are approximately 3 hours remaining. Prioritize a working, demonstrable core over breadth.

## Repository context

This repository intentionally preserves the Hack University starter structure for today:

- `README.md` — public project front page
- `devpost/` — submission write-up guidance and final copy
- `prototype/` — setup/run instructions
- `presentation/` — pitch guidance and final deck content
- `demo-video/` — video script/recording checklist
- `docs/` — NourishOS research, specifications and venture documentation
- `roadmap/` — machine-readable execution plan

Do **not** remove hackathon context until a post-hackathon cleanup task explicitly asks for it.

## Product definition

NourishOS is a visual decision-support platform that helps communities, nonprofits, city/county agencies and state economic-development officials understand local food-system conditions and turn evidence into actionable development plans.

It is not a generic chatbot. Gemma is an evidence-bound explanation and planning layer over a trustworthy Snowflake data model.

## Required sponsor/technology alignment

- **Must use Snowflake** as the authoritative data system for raw, staged, feature and geospatial indicator tables.
- **Ideally use Gemma** for multilingual stakeholder-specific plan generation. Target `google/gemma-3-4b-it` unless a spec says otherwise.
- Social Innovation / Impact must be obvious in the problem, user workflows, demo and metrics.

## Non-negotiable demo capabilities

1. Interactive geographic map focused on Florida or Miami-Dade.
2. Toggleable original-data and derived-signal layers.
3. Geography detail panel showing original indicators beside normalized derived indicators.
4. At least four derived indicators:
   - Food Access Gap Index
   - Nutrition-Health Burden
   - Production Opportunity Index
   - Food System Resilience Index
5. Food Sovereignty Score as a transparent prototype composite.
6. Generated action/development plan for at least two stakeholder types.
7. English and Spanish community-facing summary if time permits.
8. Clear data vintage/source labels.
9. Fallback screenshots/video if live services fail.

## Engineering priorities under deadline

1. **P0:** static-but-real Florida/Miami-Dade data extract, Snowflake schema/load scripts, scoring logic, map, detail panel.
2. **P1:** live Snowflake connection, Gemma-generated plans, exportable plan.
3. **P2:** polished visuals, Spanish output, comparison mode, PDF export.
4. **P3:** multi-region expansion, authentication, collaborative workflows.

If time pressure forces a choice, choose a reliable demo using precomputed outputs produced by the real pipeline over a fragile fully live integration.

## Truth and safety rules

- Never invent data values, citations, sources, partner names, user traction or impact outcomes.
- Label composite scores as prototype methodology, not validated policy indices.
- Show original indicators beside derived scores.
- Treat health and economic relationships as associations unless a cited source proves causality.
- Gemma must receive a structured evidence pack and must not invent numbers.
- Use only public aggregate data for the hackathon.

## Agent coordination rules

- Read `docs/research/source-brief.md` before changing product, documentation or architecture.
- Read `docs/specs/README.md` and `roadmap/hackathon-plan.yaml` before implementation.
- Make small mergeable commits. Do not wait for a perfect end-state before pushing.
- Keep setup instructions current in `prototype/README.md` whenever dependencies or commands change.
- Keep Devpost copy current in `devpost/README.md` whenever scope changes.
- If blocked by credentials or data access, implement the documented fallback and record the gap in `docs/specs/validation.md`.

## Definition of done for today

- Repository is public and organized.
- Judges can understand the product from README in under 60 seconds.
- Prototype can be run or convincingly demonstrated through screenshots/video.
- Snowflake usage is explicit in architecture and implementation artifacts.
- Gemma usage is explicit, with fallback documented.
- Pitch deck, demo script, white paper and business plan exist in final or near-final form.
- Devpost submission copy is ready before the deadline.
