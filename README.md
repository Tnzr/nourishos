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
- Uses a Snowflake-ready medallion architecture and an optional Gemma-compatible evidence-bound narrative layer.

## Hackathon status

Current repository state: **interactive Miami-Dade MVP implemented and merged for hackathon submission, with post-hackathon community-intake development underway.** The React + TypeScript frontend and FastAPI backend visualize 706 real census tracts, derived indicators, evidence panels, stakeholder plans, ranked economic-development leads, review-gated outreach packets with per-tract and cross-geography append-only operator approval queues, durable lead qualification status workflow, explainable party matching with review-gated connection state, QR/UTM campaign artifacts, privacy-preserving scan analytics, consented native intake forms with draft multilingual copy and localized draft QR flyers.

The demo currently runs from a frozen real-data public extract unless live Snowflake credentials are configured. Snowflake medallion DDL and a demo loader are included; the supplied hackathon PAT was blocked by Snowflake network policy, so the UI truthfully labels bundled-extract demo mode. Gemma/Hugging Face inference is optional and falls back to a deterministic evidence-bound template when unavailable.

- Final narrated UX walkthrough: [demo-video/NourishOS-UX-Walkthrough-Final.mp4](demo-video/NourishOS-UX-Walkthrough-Final.mp4)
- MLH submission fields: [devpost/mlh-submission-fields.md](devpost/mlh-submission-fields.md)
- Validation evidence: [docs/specs/validation.md](docs/specs/validation.md)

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
| [Smart agentic roadmap](docs/development-plan/nourishos-smart-agentic-roadmap.md) | Post-hackathon technical, venture, community and agentic-marketing operating roadmap |
| [Canonical agentic roadmap](roadmap/nourishos-agentic-roadmap.yaml) | Machine-readable source of truth for nodes, dependencies, evidence and readiness gates |
| [Interactive roadmap operations](docs/specs/smart-roadmap-operations.md) | Live `/?view=roadmap` app operations, activity overlay, Sentinel, persistence and safety gates |
| [Community intake operations](docs/specs/community-intake-campaigns.md) | QR/UTM targets, Google Forms pilot configuration, consented native intake, privacy and print checklist |
| [Outreach approval console](docs/specs/outreach-review-console.md) | Per-tract and cross-geography artifact review decisions, operator authentication, persistence and delivery boundaries |
| [Lead status workflow](docs/specs/lead-status-workflow.md) | Durable lead qualification statuses, append-only operator events, authentication and CRM boundaries |
| [Party connection workflow](docs/specs/party-connection-workflow.md) | Explainable candidate-party matching, editable rationale, approval-gated connection state and no-automation boundaries |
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
Map dashboard + Gemma stakeholder plans
        ↓
Review-gated outreach, QR/UTM campaigns, scan analytics, localized draft flyers and consented multilingual-draft community intake
        ↓
Community, city/county and state development actions
```

Snowflake is designed as the source of truth when configured. The hackathon demo serves the same real-data extract through FastAPI. Gemma does not calculate or retrieve facts independently; when configured, it explains deterministic, source-linked evidence packs.

## Repository map

```text
nourishos/
├── AGENTS.md              # agent operating context and deadline constraints
├── assets/diagrams/       # generated technical diagrams
├── config/                # scoring/methodology configuration
├── demo-video/            # 2:30 walkthrough script and production plan
├── devpost/               # submission copy
├── docs/                  # research, white paper, business plan, dev plan, specs
├── presentation/          # pitch deck source and PowerPoint
├── prompts/               # AI system prompts and guardrails
├── prototype/             # setup instructions
├── roadmap/               # machine-readable hackathon and post-hackathon agentic roadmaps
├── scripts/               # documentation/diagram/roadmap generation utilities
└── sql/                   # Snowflake schemas, tables and app views
```

## Submission assets

- [Pitch deck source](presentation/nourishos-pitch-deck.md)
- [Pitch deck PowerPoint](presentation/NourishOS-Pitch-Deck.pptx)
- [Demo video script](demo-video/script.md)
- [Devpost copy](devpost/nourishos-devpost.md)
- [Judge links index](devpost/judge-links.md)
- [Prototype setup](prototype/README.md)

## Principles

- Real public data or explicit fallback — never fabricated evidence.
- Original indicators remain visible beside derived scores.
- Composite scores are labeled prototype methodology until validated.
- AI output is evidence-bound, reviewed, source-aware and labeled by provider/provenance.
- Community dignity matters: frame structural barriers and assets, not deficient neighborhoods.
