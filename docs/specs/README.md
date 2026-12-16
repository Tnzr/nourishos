# NourishOS Implementation Specifications

Operational addenda:

- [Community intake and campaign QR/UTM operations](community-intake-campaigns.md)
- [Smart roadmap operations](smart-roadmap-operations.md)
- [Outreach approval console operations](outreach-review-console.md)
- [Lead qualification status workflow](lead-status-workflow.md)
- [Party matching and connection workflow](party-connection-workflow.md)

## 1. Product scope

NourishOS is a map-first food sovereignty intelligence and development-planning platform. The MVP must demonstrate a complete evidence-to-action loop:

`select geography -> inspect indicators -> compare derived signals -> generate stakeholder plan -> export/share plan`

### In scope for hackathon

- Florida-first implementation; Miami-Dade County (`12086`) is the preferred deep-dive geography.
- Census tract or county-level analysis depending on available geometry and data latency.
- Public aggregate datasets only.
- Original data layers and derived signal layers.
- Transparent prototype scoring.
- Snowflake schema, ingestion, feature-mart and query layer.
- Gemma-generated stakeholder-specific narratives where credentials permit.
- Deterministic fallback output for demo reliability.
- Screenshots/video backup.

### Out of scope for hackathon

- User authentication and multi-tenant accounts.
- Household-level or personally identifiable data.
- Validated causal claims.
- Full national data ingestion.
- Production-grade collaborative editing.
- Real procurement or government system integration.

## 2. User personas and workflows

### Resident / community member

Needs practical awareness and a path to action. Workflow: select neighborhood -> understand access, affordability and local resources -> receive plain-language English/Spanish summary -> identify programs, assets and organizing steps.

### Community organization / food council

Needs evidence for outreach, grant writing and program design. Workflow: select service area -> see high-need/high-opportunity areas -> generate evidence-backed concept note -> identify metrics and partners.

### City/county planner

Needs prioritization and implementation planning. Workflow: compare neighborhoods -> evaluate intervention options -> export phased development plan with locations, stakeholders, metrics and risks.

### State/economic-development official

Needs systemic investment intelligence. Workflow: compare counties -> identify regional gaps and opportunity zones -> link interventions to quality of life, local economic activity, workforce stability, health-cost containment and resilience.

## 3. Experience requirements

### Map page

Must be the first meaningful screen. Required controls:

- Geography search/select.
- Layer category toggles: Access, Affordability/Need, Health, Production Opportunity, Resilience, Composite.
- Original/derived display mode or clear grouping.
- Geography click/hover detail.
- Legend with units, source and year.
- Color scale that does not imply moral judgment; use neutral diverging/sequential palettes.

### Detail panel

For the selected geography, show:

- Name and GEOID.
- Population and key socioeconomic indicators.
- Food access and retail indicators.
- Food insecurity/food cost indicators when available.
- Health burden indicators.
- Resilience/hazard indicators.
- Derived scores with small explanations.
- Data vintage and confidence/freshness badges.
- CTA: `Generate development plan`.

### Plan page/modal

Inputs:

- Stakeholder type: resident, community organization, city/county planner, state official.
- Language: English initially; Spanish stretch goal.
- Intervention focus: all, access, production, distribution, resilience, economic development.

Output sections:

1. Evidence snapshot.
2. Priority challenges.
3. Local assets/opportunities.
4. Recommended interventions.
5. Implementation phases.
6. Partners/stakeholders.
7. Measurement KPIs.
8. Risks and assumptions.
9. Source references/data vintages.

## 4. Derived indicator specifications

All normalized scores use 0-100. Use percentile normalization within the active geography unless a spec says otherwise. Store both raw value and normalized value. Higher scores must be clearly defined as either higher need or higher capacity.

### Food Access Gap Index

Higher = worse access / higher need.

Inputs: retailer distance or access measure, low-income population share, vehicle access, SNAP retailer density, transit/proxy availability.

### Affordability & Need Index

Higher = greater economic need.

Inputs: poverty/deep poverty, median income inverse, food insecurity rate, food budget shortfall, meal cost, assistance eligibility/participation gap.

### Nutrition-Health Burden

Higher = greater diet-sensitive health burden co-located with access/need.

Inputs: diabetes, obesity, high blood pressure, poor physical health, disability/health-related social needs where available.

### Production Opportunity Index

Higher = stronger local production opportunity.

Inputs: agricultural land/sales where available, vacant/public land if available, farmers markets/local-food infrastructure, workforce, climate/water/energy suitability proxies.

### Distribution & Infrastructure Capacity

Higher = stronger capacity.

Inputs: food hubs, wholesalers, processing/storage, transportation access, community kitchens, pantry/network assets. May be partially qualitative in MVP if data sparse.

### Food System Resilience Index

Higher = higher exposure/lower resilience. Name output carefully as `resilience_risk` if higher means risk.

Inputs: FEMA hazards, social vulnerability, community resilience inverse, retailer concentration/redundancy, supply-chain disruption proxies.

### Food Sovereignty Score

Higher = stronger overall sovereignty/capacity. Prototype weighting:

- Access capacity: 25%
- Affordability/economic security: 20%
- Health environment: 20%
- Production opportunity: 15%
- Distribution/infrastructure: 10%
- Resilience capacity: 10%

Implementation must invert need-oriented inputs where necessary. The score is a prototype and must display methodology.

### Intervention Priority Score

Higher = stronger priority for intervention. Use a transparent weighted blend of need, feasibility, impact and equity. Do not present as an objective truth.

## 5. Architecture

Recommended fastest architecture:

- Streamlit frontend for speed and visualization.
- Python data/scoring pipeline.
- Snowflake as authoritative data warehouse.
- Snowpark or SQL transformations for feature marts.
- PyDeck/Folium map rendering.
- Gemma service abstraction.
- Markdown export initially; PDF export stretch goal.

```mermaid
flowchart LR
    A[Public datasets\nUSDA, Census, CDC, FEMA] --> B[Python ingestion]
    B --> C[(Snowflake RAW)]
    C --> D[(Snowflake STAGED)]
    D --> E[Snowpark/SQL feature marts]
    E --> F[(Snowflake FEATURES)]
    F --> G[Evidence-pack builder]
    G --> H[Streamlit map dashboard]
    G --> I[Gemma planner]
    I --> H
    H --> J[Markdown/PDF export]
    F --> K[Cached demo extracts]
    K --> H
```

## 6. Snowflake requirements

Minimum credible usage:

- SQL DDL for schemas/tables.
- Load raw public data into Snowflake.
- SQL or Snowpark transformations produce feature tables.
- Application queries Snowflake when configured.
- Demo mode may use cached extracts exported from the same feature mart.

Suggested database: `NOURISHOS`

Schemas:

- `RAW` — immutable source extracts.
- `STAGED` — typed, cleaned, deduplicated records.
- `FEATURES` — geography-level feature marts and scores.
- `APP` — views optimized for application reads.
- `META` — source registry, load audit, methodology versions.

Use `GEOGRAPHY` type where available; otherwise preserve GEOID plus geometry files separately.

## 7. Gemma requirements

Default target: `google/gemma-3-4b-it` instruction-tuned model.

Service interface:

```python
generate_plan(evidence_pack: dict, stakeholder: str, language: str = "en") -> PlanResult
```

The evidence pack must contain:

- geography identity
- raw indicators with units and vintages
- normalized indicators
- score methodology version
- top positive assets and negative needs
- data confidence/freshness notes
- citations/source registry IDs

Prompt rules:

- Use only supplied evidence.
- Do not invent numeric claims.
- If data is missing, state uncertainty.
- Distinguish association from causation.
- Write in plain language appropriate to stakeholder.
- Include implementation phases and measurable KPIs.

Fallback behavior: if Gemma endpoint/model is unavailable, use deterministic section templates populated from the same evidence pack. Label output as deterministic fallback in internal validation, but do not misrepresent it as Gemma-generated.

## 8. Data ingestion priorities

Priority order:

1. Census tract/county boundaries for Florida/Miami-Dade.
2. ACS socioeconomic variables.
3. USDA SRAM/FARA access data.
4. USDA SNAP retailer points.
5. CDC PLACES health indicators.
6. Feeding America county-level food insecurity and food-cost data if accessible without manual restriction.
7. USDA Food Environment Atlas county indicators.
8. FEMA National Risk Index.

If full ingestion is too slow, use a small real sample extracted from official sources and document exact coverage. Do not use synthetic numeric data presented as real.

## 9. Configuration

Required `.env.example` keys:

```bash
DEMO_MODE=true
SNOWFLAKE_ACCOUNT=
SNOWFLAKE_USER=
SNOWFLAKE_PASSWORD=
SNOWFLAKE_ROLE=
SNOWFLAKE_WAREHOUSE=
SNOWFLAKE_DATABASE=NOURISHOS
SNOWFLAKE_SCHEMA=APP
GEMMA_PROVIDER=disabled
GEMMA_MODEL=google/gemma-3-4b-it
HF_TOKEN=
GEMMA_ENDPOINT_URL=
```

Never commit real secrets.

## 10. Validation and QA

Minimum checks:

- App starts with `DEMO_MODE=true` and no external credentials.
- Map loads in under 5 seconds on demo data.
- At least four layers toggle without error.
- Selecting a geography renders original and derived indicators.
- Plan generation returns output for community organization and city/county planner.
- No uncited numeric claims are generated outside evidence pack.
- Setup instructions in `prototype/README.md` match actual commands.
- Public repo links work in incognito.

Record status in `docs/specs/validation.md`.

## 11. Submission assets

Must be ready before 4 PM:

- README transformed from template to NourishOS project front page.
- `prototype/README.md` with working setup steps.
- `devpost/nourishos-devpost.md` final copy.
- `presentation/nourishos-pitch-deck.md` and deck artifact if feasible.
- `demo-video/script.md` timestamped script.
- Screenshots in `assets/`.
- White paper and business plan under `docs/`.

## 12. Post-hackathon cleanup backlog

Do after submission, not before:

- Remove irrelevant Hack University instructional text.
- Replace hackathon fallback modes with production connectors.
- Validate index methodology with advisors.
- Add national ingestion and incremental refresh.
- Add authentication, organizations and saved plans.
- Add public-comment/co-design workflows.
- Build grant-matching and implementation-cost modules.
