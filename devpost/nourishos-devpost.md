# NourishOS Devpost Submission Copy

## Project title

NourishOS — Food Sovereignty Intelligence Platform

## Elevator pitch

NourishOS turns fragmented food-system data into evidence-bound community and economic-development decisions.

## Inspiration

Every community already has food data, but very few have a shared way to turn it into decisions. USDA atlases, Census tables, CDC health estimates, FEMA hazard data and retailer registries each describe part of the problem, yet community organizations and public officials still write high-stakes plans from disconnected spreadsheets.

We built NourishOS around a simple idea: food sovereignty is not just awareness. It is the practical capacity of a community to access, afford, produce, distribute and govern nutritious food — and that capacity can be mapped, discussed, funded and measured.

## What it does

NourishOS is a map-first decision-support platform. The hackathon prototype visualizes 706 real Miami-Dade census tracts across transparent derived indicators:

- Food Access Gap
- Affordability Need
- Nutrition-Health Burden
- Production Opportunity
- Resilience Risk
- Food Sovereignty Score
- Intervention Priority

Selecting a tract reveals original indicators beside normalized scores, source vintages, methodology, confidence and missing-data flags. Users can generate stakeholder-specific plans for residents, community organizations, city/county planners and state economic-development officials.

NourishOS also ranks economic-development leads where unmet need meets local production opportunity. For each lead it generates a reviewable investment thesis, compares intervention cost scenarios, qualifies seeded government/NGO/community targets, and prepares outreach email copy, a petition draft and a personalized QR-coded flyer. It does **not** autonomously contact officials, send outreach or submit petitions: human review remains the control point.

## How we built it

- **React + TypeScript + MapLibre GL:** hosted-ready map-first decision surface.
- **Python + FastAPI:** evidence, geography, lead, plan and outreach APIs.
- **Snowflake-ready architecture:** medallion DDL and loader for raw, feature, application and metadata layers.
- **Evidence-pack design:** AI narration is constrained to deterministic structured evidence and labeled by provenance.
- **Gemma/Hugging Face-compatible path:** optional runtime inference when valid credentials are configured; deterministic fallback otherwise.
- **ElevenLabs:** natural voice narration for the final UX walkthrough.
- **Public data:** USDA Food Access Research Atlas, Census/ACS or Census Reporter fallback, CDC PLACES, FEMA National Risk Index and public tract geometry.

The demo currently runs from a frozen real-data extract produced by the same pipeline when live Snowflake credentials are unavailable. The supplied hackathon Snowflake PAT was blocked by Snowflake network policy, so the interface truthfully labels bundled-extract demo mode rather than claiming a live warehouse session.

## Challenges we ran into

The hardest problem was not visualizing data; it was making fragmented public evidence interoperable without hiding uncertainty. Sources use different geographies, vintages, units and confidence. We addressed this by keeping original indicators visible beside derived scores, versioning methodology weights, exposing missing data as N/A rather than zero, and constraining generated narratives to evidence packs.

We also had to correct real implementation issues under deadline pressure: Census API access, invalid tract ring nesting, production-map WebGL workers, affordability data coverage, reviewer-identified API security issues and safe Snowflake loading behavior.

## Accomplishments that we're proud of

- Built a working React/FastAPI MVP over 706 real Miami-Dade census tracts.
- Added ranked economic-development leads connecting need, opportunity, population and illustrative benefit-cost screening.
- Added review-gated outreach packets with investment thesis, seeded institutional targets, petition draft and personalized QR flyer artifacts.
- Created a transparent indicator framework connecting access, affordability, health, production and resilience.
- Produced a visual white paper, business plan, development plan, pitch deck and final narrated UX walkthrough.
- Fixed security and correctness issues identified through automated review before submission.

## What we learned

Food-system innovation is as much a data-governance problem as an AI problem. A model can summarize evidence, but public trust comes from lineage, uncertainty, transparent weights, human review and community participation. Local-food economic claims must be scenario-based: local production can support resilience and economic development, but impact depends on context and should not be overpromised.

## What's next

1. Connect a policy-compliant live Snowflake warehouse using least-privilege credentials.
2. Validate indicator usefulness with community and public-sector reviewers.
3. Replace seeded outreach targets with verified institution/contact datasets behind a compliance workflow.
4. Expand from Miami-Dade to Florida and then national tract-level coverage.
5. Add collaborative proposals, public-comment workflows and grant matching.

## Built with

React, TypeScript, Python, FastAPI, MapLibre GL, Snowflake architecture, ElevenLabs, Hugging Face/Gemma-compatible inference, USDA Food Access Research Atlas, Census ACS/Census Reporter, CDC PLACES and FEMA National Risk Index.

## Links

- GitHub repository: https://github.com/Tnzr/nourishos
- Demo video: [`demo-video/NourishOS-UX-Walkthrough-Final.mp4`](../demo-video/NourishOS-UX-Walkthrough-Final.mp4)
- MLH field copy: [`devpost/mlh-submission-fields.md`](mlh-submission-fields.md)
- Pitch deck: [`presentation/NourishOS-Pitch-Deck.pptx`](../presentation/NourishOS-Pitch-Deck.pptx)
- White paper: [`docs/whitepaper/nourishos-whitepaper.md`](../docs/whitepaper/nourishos-whitepaper.md)
- Business plan: [`docs/business-plan/nourishos-business-plan.md`](../docs/business-plan/nourishos-business-plan.md)
- Development plan: [`docs/development-plan/nourishos-development-plan.md`](../docs/development-plan/nourishos-development-plan.md)
