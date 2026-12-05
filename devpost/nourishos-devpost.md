# NourishOS Devpost Submission Copy

## Project title

NourishOS — Food Sovereignty Intelligence Platform

## Elevator pitch

NourishOS helps communities and public officials turn fragmented food-system data into visual food-sovereignty intelligence and evidence-bound development plans.

## Inspiration

Every community has food data, but very few have a shared way to turn it into decisions. USDA atlases, Census tables, CDC health estimates, FEMA hazard data and retailer registries all describe parts of the problem, yet community organizations and public officials still write high-stakes plans from disconnected spreadsheets.

We built NourishOS around a simple idea: food sovereignty is not just awareness. It is the practical capacity of a community to access, afford, produce, distribute and govern nutritious food — and that capacity can be mapped, discussed, funded and measured.

## What it does

NourishOS is a map-first decision-support platform. Users select a county or census tract, inspect original public indicators beside transparent derived signals, and generate stakeholder-specific development plans.

The prototype framework includes:

- Food Access Gap Index
- Affordability and Need Index
- Nutrition-Health Burden
- Production Opportunity Index
- Distribution and Infrastructure Capacity
- Food System Resilience Risk
- Food Sovereignty Score
- Intervention Priority Score

A resident can understand local resources and organizing opportunities. A nonprofit can build grant evidence. A city or county planner can compare interventions and export a phased development plan. A state official can identify regional investment zones linked to quality of life, local economic activity, health-cost containment scenarios and resilience.

## How we built it

- **Snowflake:** authoritative data system for raw, staged, feature and application-ready geospatial tables.
- **Snowpark/SQL:** indicator transformations, feature marts, scoring and data-quality lineage.
- **Gemma:** multilingual, stakeholder-specific plan narratives generated only from structured evidence packs.
- **Python:** ingestion, scoring, validation and export pipeline.
- **React + TypeScript frontend with Python FastAPI backend:** hosted geographic visualization, evidence panels and plan workflow; Streamlit retained only as fallback.
- **Public data sources:** USDA, Census ACS, CDC PLACES, FEMA National Risk Index and SNAP retailer data.

The architecture and documentation are designed so the demo can run live against Snowflake or in a documented demo mode using cached extracts produced by the same schema.

## Challenges we ran into

The hardest problem was not visualizing data; it was making fragmented public evidence interoperable without hiding uncertainty. Sources use different geographies, vintages, units and levels of confidence. We addressed this by requiring original indicators to remain visible beside derived scores, versioning methodology weights, exposing missing data and constraining Gemma to structured evidence packs rather than open-ended generation.

## Accomplishments that we're proud of

- Designed a complete Snowflake-native food sovereignty intelligence architecture.
- Created a transparent indicator framework connecting food access, affordability, health, production, distribution and resilience.
- Produced a visual learning white paper, business plan, development plan and technical diagram library.
- Defined an evidence-bound Gemma workflow with explicit anti-hallucination guardrails.
- Built a working React + TypeScript / FastAPI MVP over a frozen real Miami-Dade extract: 706 census tracts, seven derived map layers, tract evidence panels and deterministic plan generation.
- Verified the demo end-to-end: unit/evidence tests pass, production frontend build passes, map interaction and evidence-bound fallback planning pass.

## What we learned

Food-system innovation is as much a data-governance problem as an AI problem. A model can summarize evidence, but public trust comes from lineage, uncertainty, transparent weights, human review and community participation. We also learned that local-food economic claims must be scenario-based: local production can support resilience and economic development, but impact depends on context and should not be overpromised.

## What's next

1. Complete the Florida/Miami-Dade interactive MVP.
2. Validate indicator usefulness with community and public-sector reviewers.
3. Run a 90-day pilot producing three prioritized development plans.
4. Expand from Florida to national tract-level coverage.
5. Add collaborative proposal, public-comment and grant-matching workflows.

## Built with

Snowflake, Snowpark, Python, FastAPI, React, TypeScript, Effect-style typed services, MapLibre GL, Gemma, USDA Food Access Research Atlas, USDA Food Environment Atlas, Census ACS, CDC PLACES, FEMA National Risk Index, USDA SNAP Retailer Locator.

## Links

- GitHub repository: https://github.com/Tnzr/nourishos
- Demo video: [`demo-video/NourishOS-UX-Walkthrough.mp4`](../demo-video/NourishOS-UX-Walkthrough.mp4) — 2:18 narrated UX walkthrough
- Pitch deck: [`presentation/NourishOS-Pitch-Deck.pptx`](../presentation/NourishOS-Pitch-Deck.pptx)
- White paper: [`docs/whitepaper/nourishos-whitepaper.md`](../docs/whitepaper/nourishos-whitepaper.md)
- Business plan: [`docs/business-plan/nourishos-business-plan.md`](../docs/business-plan/nourishos-business-plan.md)
- Development plan: [`docs/development-plan/nourishos-development-plan.md`](../docs/development-plan/nourishos-development-plan.md)
