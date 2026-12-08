# NourishOS Documentation Index

## Core documents

- [Research source brief](research/source-brief.md) — cited evidence base, data sources, indicator model, risks and demo path.
- [White paper](whitepaper/nourishos-whitepaper.md) — prototype methodology, architecture, validation plan and governance model.
- [White paper PDF](whitepaper/NourishOS-White-Paper.pdf) — print-ready export.
- [Business plan](business-plan/nourishos-business-plan.md) — customers, pilots, business model, cost posture, risks and 18-month commercialization path.
- [Business plan PDF](business-plan/NourishOS-Business-Plan.pdf) — print-ready export.
- [Development plan](development-plan/nourishos-development-plan.md) — implementation-ready roadmap referencing the white paper.
- [Development plan PDF](development-plan/NourishOS-Development-Plan.pdf) — print-ready export.
- [Smart agentic roadmap](development-plan/nourishos-smart-agentic-roadmap.md) — post-hackathon operating roadmap for technical, venture, social-initiative and agentic-marketing development.
- [Canonical agentic roadmap](../roadmap/nourishos-agentic-roadmap.yaml) — machine-readable nodes, dependencies, evidence labels and readiness gates.
- [Generated roadmap projection](../roadmap/nourishos-agentic-roadmap.generated.md) — Mermaid/table projection generated from the canonical YAML.
- [Interactive smart roadmap operations guide](specs/smart-roadmap-operations.md) — live API/UI, activity overlay, Sentinel, persistence, safety gates and operator/agent instructions.

## Implementation handoff

- [Implementation specifications](specs/README.md) — product scope, UX, architecture, Snowflake, Gemma, validation and submission requirements.
- [Data contract](specs/data-contract.md) — schemas, tables, GEOIDs, evidence-pack JSON and data-quality rules.
- [OpenMel/multi-agent dispatch](specs/openmel-dispatch.md) — workstream ownership and first-30-minute artifacts.
- [OpenMel master prompt](specs/openmel-master-prompt.md) — copy-paste delegation prompt.
- [Demo video specification](specs/demo-video.md) — 2:30 narrated UX walkthrough plan.
- [Validation log](specs/validation.md) — current evidence and remaining checks.
- [Integration log](specs/integration-log.md) — completed work, active work and blockers.
- [Hackathon roadmap](../roadmap/hackathon-plan.yaml) — machine-readable critical path to the 4 PM deadline.

## Presentation and submission

- [Pitch deck source](../presentation/nourishos-pitch-deck.md)
- [Pitch deck PowerPoint](../presentation/NourishOS-Pitch-Deck.pptx)
- [Demo video script](../demo-video/script.md)
- [Devpost copy](../devpost/nourishos-devpost.md)

## Technical diagrams

Generated diagrams live in [`assets/diagrams`](../assets/diagrams/) and are reproducible with:

```bash
python3 scripts/generate_diagrams.py
```

The diagram set covers system context, data pipeline, Snowflake lineage, indicator framework, scoring, evidence/AI guardrails, user journey, deployment, governance, validation and implementation roadmap.
