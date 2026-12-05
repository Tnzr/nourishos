# NourishOS — Food Sovereignty Intelligence Platform

**NourishOS turns fragmented food-system data into actionable community and economic development plans.**

It helps residents, community organizations, city/county agencies and state officials understand local food access, affordability, health burden, production capacity and resilience — then generates evidence-bound development plans from a transparent Snowflake data model.

![NourishOS system context](assets/diagrams/system-context.png)

## Why this matters

Public food-system evidence is fragmented across USDA atlases, Census tables, CDC health estimates, FEMA hazard data and retailer registries. Communities are asked to design grants, programs and investments without a shared neighborhood evidence base.

NourishOS connects three outcomes:

1. **Quality of life** — reduced hunger, lower time/cost burden, stronger household stability.
2. **Economic development** — stronger local food businesses, better supply-chain coordination, reduced leakage of food spending.
3. **Public ROI** — better grant targeting, health-cost containment scenarios, resilience to disasters and more accountable capital allocation.

## What the platform does

- Maps original indicators and derived food-sovereignty signals by county or census tract.
- Shows raw values beside normalized scores, source vintages, confidence and missing-data flags.
- Computes transparent prototype indicators including:
  - Food Access Gap Index
  - Affordability & Need Index
  - Nutrition-Health Burden
  - Production Opportunity Index
  - Food System Resilience Risk
  - Food Sovereignty Score
- Generates stakeholder-specific plans for residents, nonprofits, city/county planners and state officials.
- Uses Snowflake as the authoritative data system and Gemma as an evidence-bound narrative layer.

## Hackathon status

Current repository state: **working React + TypeScript / FastAPI MVP in truthful demo mode**, plus documentation, research, architecture and implementation specifications.

Verified locally on 2026-12-05:

- 706 real Miami-Dade census tracts in the frozen public-data extract.
- `python3 -m pytest tests -q`: **15 passed**.
- `cd frontend && npm run build`: **passes**.
- UI walkthrough verified: choropleth map, derived-layer toggles, tract evidence panel and deterministic plan generation.
- Live Snowflake and Gemma are **not yet configured**; demo mode and `template_fallback` are labeled explicitly.

![NourishOS React MVP](assets/screenshots/react-map-clean.png)

## Documentation

| Document | Purpose |
|---|---|
| [Research source brief](docs/research/source-brief.md) | Cited evidence base, data sources, indicator model and demo path |
| [White paper](docs/whitepaper/nourishos-whitepaper.md) | Visual learning white paper: methodology, architecture, validation and governance |
| [White paper PDF](docs/whitepaper/NourishOS-White-Paper.pdf) | Print-ready export |
| [Business plan](docs/business-plan/nourishos-business-plan.md) | Market, pilots, cost model, risks and commercialization path |
| [Business plan PDF](docs/business-plan/NourishOS-Business-Plan.pdf) | Print-ready export |
| [Development plan](docs/development-plan/nourishos-development-plan.md) | Implementation roadmap referencing the white paper |
| [Development plan PDF](docs/development-plan/NourishOS-Development-Plan.pdf) | Print-ready export |
| [Implementation specs](docs/specs/README.md) | Product, architecture, Snowflake, Gemma, UX and validation requirements |
| [OpenMel dispatch](docs/specs/openmel-dispatch.md) | Multi-agent workstream ownership and sequencing |
| [Hackathon roadmap](roadmap/hackathon-plan.yaml) | Machine-readable execution plan |

## Technical diagrams

Generated diagrams in [`assets/diagrams`](assets/diagrams/) cover:

- System context
- Data pipeline
- Snowflake medallion lineage
- Indicator framework
- Scoring pipeline
- Evidence-bound Gemma planning loop
- Stakeholder user journey
- Deployment architecture
- Governance flow
- Validation loop
- Implementation roadmap

Regenerate them with:

```bash
python3 scripts/generate_diagrams.py
```

## Architecture

```text
Public datasets
  USDA · Census · CDC · FEMA · local assets
        ↓
Snowflake RAW → STAGED → FEATURES → APP views
        ↓
Evidence-pack builder
        ↓
React/FastAPI dashboard + evidence-bound stakeholder plans
        ↓
Community, city/county and state development actions
```

Snowflake is the source of truth. Gemma does not calculate or retrieve facts independently; it explains deterministic, source-linked evidence packs.

## Repository map

```text
nourishos/
├── AGENTS.md              # agent operating context and deadline constraints
├── app/                   # Streamlit fallback/reference implementation
├── assets/diagrams/       # generated technical diagrams
├── assets/screenshots/    # verified demo screenshots
├── backend/               # FastAPI backend serving evidence, GeoJSON and plans
├── config/                # scoring/methodology configuration
├── data/                  # frozen real public-data extracts and scored tracts
├── demo-video/            # 2:30 walkthrough script and production plan
├── devpost/               # submission copy
├── docs/                  # research, white paper, business plan, dev plan, specs
├── presentation/          # pitch deck source and PowerPoint
├── frontend/              # React + TypeScript + Vite primary demo frontend
├── prompts/               # AI system prompts and guardrails
├── prototype/             # setup instructions
├── roadmap/               # machine-readable hackathon execution plan
├── scripts/               # ingestion, scoring, documentation and diagram utilities
├── tests/                 # scoring and evidence-bound output tests
└── sql/                   # Snowflake schemas, tables and app views
```

## Submission assets

- [Pitch deck source](presentation/nourishos-pitch-deck.md)
- [Pitch deck PowerPoint](presentation/NourishOS-Pitch-Deck.pptx)
- [Narrated UX walkthrough MP4](demo-video/NourishOS-UX-Walkthrough.mp4)
- [Demo video script](demo-video/script.md)
- [Devpost copy](devpost/nourishos-devpost.md)
- [Prototype setup](prototype/README.md)

## Principles

- Real public data or explicit fallback — never fabricated evidence.
- Original indicators remain visible beside derived scores.
- Composite scores are labeled prototype methodology until validated.
- Gemma output is evidence-bound, reviewed and source-aware.
- Community dignity matters: frame structural barriers and assets, not deficient neighborhoods.
