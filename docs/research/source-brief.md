# NourishOS Research Source Brief

## Product direction from Bryan

NourishOS is a Food Sovereignty Intelligence Platform. It connects food sovereignty intelligence and awareness to actionable development plans coordinated across residents, community organizations, city officials, county agencies and state policymakers. The intended career alignment is sustainable automation, socioeconomic growth, government quality-of-life/GDP impact, mapping intelligence, AI-assisted decision support and community empowerment. It should not be framed as a generic chatbot. The product is a visual decision-support and planning system whose core asset is a trustworthy geospatial data model.

## Hackathon constraints

- Repository structure comes from HACKUNIVERSITYWORLDWIDE/starter-hackathon-project.
- Must use Snowflake.
- Ideally uses open Gemma models.
- Social Innovation / Impact framing.
- Judges value a simple working prototype, clear visuals, a concise story, a 2-minute demo and documentation that makes setup easy.
- The hackathon demo can focus on Florida/Miami-Dade while the architecture remains national.

## Key framing

Food security is a household condition of access to enough food for an active, healthy life. Food sovereignty is broader: the practical capacity of a community to access, produce, distribute and govern affordable, nutritious, culturally appropriate food in a resilient way. NourishOS operationalizes that broad concept into measurable spatial indicators and intervention planning.

NourishOS should connect three outcomes:
1. Quality of life: reduced hunger, improved nutrition, less time/cost burden, stronger household stability.
2. Economic development: local food-business formation, supply-chain coordination, workforce opportunities, reduced leakage of food spending, better use of public land and incentives.
3. Public ROI: avoided health-cost burden, improved targeting of grants and programs, resilience to disasters and supply shocks, more accountable capital allocation.

## Evidence base and source facts

### USDA ERS household food security

USDA ERS reports that in 2024, 86.3% of U.S. households were food secure and 13.7% (18.3 million households) were food insecure at some time during the year. 8.3% had low food security and 5.4% had very low food security. 9.1% of households with children had food insecurity among children or adults. Food-insecure households are those uncertain of having or unable to acquire enough food because of insufficient money or other resources.
Source: https://www.ers.usda.gov/topics/food-nutrition-assistance/food-security-in-the-us/key-statistics-graphics
Report: https://www.ers.usda.gov/publications/113622

### USDA Food Access Research Atlas / SNAP Retailer Access Map

The USDA Food Access Research Atlas now includes the SNAP-authorized Retailer Access Map (SRAM) and Large Retailer Access Map (LRAM). It provides machine-readable CSV/Excel data and GIS map services. SRAM uses 2020 census tract polygons. The current download page lists 2025 SRAM data and the 2019 LRAM data. These measures highlight neighborhoods where distance and transportation barriers may limit access to food retailers, affecting travel time, cost and shopping frequency.
Source: https://ers.usda.gov/data-products/food-access-research-atlas/download-the-data
Overview: https://ers.usda.gov/data-products/food-access-research-atlas

### USDA Food Environment Atlas

The USDA Food Environment Atlas contains more than 300 variables in machine-readable CSV and Excel formats. Variables cover food environment factors at state/county levels and use FIPS/GEOID identifiers. This is a strong county-level input for food-store access, assistance participation, food prices, local food infrastructure, demographics and health-related contextual indicators.
Source: https://ers.usda.gov/data-products/food-environment-atlas/data-access-and-documentation-downloads

### Feeding America Map the Meal Gap

Map the Meal Gap estimates local food insecurity for overall population, children, older adults, seniors, selected income levels and selected racial/ethnic groups. It also estimates federal nutrition program eligibility, weekly food budget shortfall, annualized shortfall and average meal cost. The methodology analyzes relationships at the state level between food insecurity and factors such as poverty, unemployment, homeownership, disability prevalence and median income, then applies coefficient estimates at county and congressional district levels. Data inputs include CPS-FSS, ACS and BLS.
Sources:
- https://www.feedingamerica.org/research/map-the-meal-gap/how-we-got-the-map-data
- https://www.feedingamerica.org/research/map-the-meal-gap/by-county
- https://feedingamerica.org/sites/default/files/2025-05/Map%20the%20Meal%20Gap%202025%20Report.pdf

### CDC PLACES

CDC PLACES provides model-based estimates for health outcomes, prevention, health-risk behaviors, disabilities, health status and health-related social needs at county, place, census tract and ZCTA levels. It supports targeted public-health interventions and resource allocation. Relevant measures can include diabetes, obesity, high blood pressure, poor physical/mental health, food insecurity-related social needs where available, and other chronic disease indicators.
Sources:
- https://www.cdc.gov/places/tools/data-portal.html
- https://data.cdc.gov/500-Cities-Places/PLACES-Census-Tract-Data-GIS-Friendly-Format-2025-/yjkw-uj5s

### USDA SNAP retailer locator

USDA provides current and historical SNAP retailer data with retailer name, type, address, latitude/longitude and authorization dates. The current retailer feature layer is updated periodically and includes store type classification and participation indicators. This supports fine-grained access, retail density, food-access gap and intervention site analysis.
Sources:
- https://www.fna.usda.gov/snap/retailer-locator
- https://www.fna.usda.gov/snap/retailer-locator/data
- https://services.arcgis.com/njFNhDsUCentVYJW/arcgis/rest/services/snap_retailer_location_data/FeatureServer/47

### Census ACS

The Census ACS API provides social, economic, housing and demographic estimates down to census tract and block group levels. Relevant variables include population, income, poverty, race/ethnicity, language, disability, vehicle access, internet access, housing cost burden and commuting patterns. These are required for access burden, equity, multilingual communication and resilience analysis.
Sources:
- https://www.census.gov/programs-surveys/acs/data/data-via-api.html
- https://www.census.gov/data/developers/data%2Dsets/acs%2D5year.html

### FEMA National Risk Index

FEMA National Risk Index v1.20 provides county and census-tract baseline risk measurements for 18 natural hazards, expected annual loss, social vulnerability and community resilience. In Florida, hurricane, coastal flooding, inland flooding, heat and lightning are particularly relevant to food-system continuity and emergency food access.
Source: https://www.fema.gov/about/openfema/data-sets/national-risk-index-data

### Economic and health burden of food insecurity

A 2019 study in Preventing Chronic Disease estimated that food-insecure adults had annual healthcare expenditures $1,834 higher than food-secure adults, with a median state-level annual healthcare cost associated with food insecurity of $687 million and median county-level cost of $4.433 million. Use this as evidence of association and policy relevance, not as a claim that NourishOS directly saves that amount.
Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC6741857/

USDA AMS notes that communities increasingly regard expansion of local food marketing as a component of economic development strategies, but many efforts lack rigorous assessment because local-food data are scarce. This validates a measurement and planning platform.
Source: https://www.ams.usda.gov/publications/content/economics-local-food-systems-toolkit-guide-community-discussions-assessments

A systematic review of food relocalization multipliers cautions that local-food economic claims are context-dependent. NourishOS should present ROI as scenario-based and transparent rather than guaranteed.
Source: https://www.mdpi.com/2071-1050/12/9/3524

### Funding and market-pull evidence

USDA NIFA Community Food Projects Competitive Grants Program has estimated total program funding of $4.8M, awards from $25,000 to $400,000, and requires projects designed to become self-reliant while meeting short- and long-term food and nutrition security goals.
Source: https://www.nifa.usda.gov/grants/funding-opportunities/community-food-projects-competitive-grants-program

USDA AMS Local Food Promotion Program funds planning, implementation and turnkey projects. Planning projects range from $25,000 to $100,000, implementation projects from $100,000 to $500,000, and turnkey projects from $50,000 to $100,000. Eligible entities include local governments, nonprofits, food councils, economic development corporations, producer networks and agricultural businesses/cooperatives.
Source: https://www.ams.usda.gov/services/grants/lfpp

These programs demonstrate a real buyer/partner need for needs assessment, feasibility studies, coordination, performance measurement and evidence-backed implementation plans.

### Existing tools and differentiation

USDA atlases are authoritative but fragmented and mostly descriptive. CDC PLACES is health-focused. Feeding America's Map the Meal Gap explains food insecurity but is not a local intervention planning system. PolicyMap and Esri provide broad GIS/data platforms but require expertise and do not produce food-sovereignty development plans out of the box. Johns Hopkins' Maryland Food System Mapping resource showed the value of integrated food-system mapping, but the project was retired in 2023. Recent research on participatory food-system dashboards argues municipalities lack tailored tools to track food-system performance at the disaggregation needed to address equity gaps.

NourishOS differentiation:
1. Snowflake-native, reproducible indicator pipeline.
2. Original and derived indicators exposed transparently.
3. Geospatial decision support rather than static reporting.
4. Audience-specific action plans generated with open Gemma models.
5. Intervention scenarios and public ROI framing.
6. Community-facing multilingual explanation plus government-facing policy/economic analysis.

## Snowflake architecture evidence

Snowflake trial accounts provide free evaluation usage; Snowflake pricing is consumption-based across storage, compute and transfer. This fits a cost-conscious hackathon and pilot strategy. Source: https://docs.snowflake.com/en/user-guide/admin-trial-account and https://www.snowflake.com/en/pricing-options/calculator/feedback-faqs/

Snowflake supports geospatial analysis, Snowpark dataframes, Marketplace data and Streamlit in Snowflake. Snowflake Cortex Search provides low-latency hybrid vector/keyword search over Snowflake data and supports retrieval-augmented generation applications. Cortex also offers vector embedding functions. NourishOS can use Snowflake as the authoritative data system, even when Gemma runs outside Snowflake.
Sources:
- https://www.snowflake.com/en/developers/guides/using-snowflake-cortex-and-streamlit-with-geospatial-data/
- https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/cortex-search-overview
- https://docs.snowflake.com/en/user-guide/snowflake-cortex/vector-embeddings

## Gemma evidence

Gemma 3 open-weight models are available in 1B, 4B, 12B and 27B parameter sizes, with instruction-tuned variants. The 4B/12B/27B models support text+image inputs, 128K context and over 140 languages. This makes Gemma appropriate for multilingual community communication, structured output and potentially map/image-aware explanations. A hackathon implementation can use Gemma 3 4B IT locally or through a hosted inference endpoint, with a deterministic evidence pack passed as structured JSON.
Sources:
- https://huggingface.co/blog/gemma3
- https://developers.googleblog.com/introducing-gemma3/
- https://huggingface.co/collections/google/gemma-3-release

## Initial indicator model

### Original input layers

Food access and retail:
- SNAP retailer locations/types
- Large retailer access measures
- Farmers markets, CSA/local food infrastructure where available
- Grocery/superstore density and distance

Population and equity:
- Population, income, poverty, deep poverty
- Race/ethnicity, language, age, disability
- Vehicle access, transit dependence, internet access

Food insecurity and cost:
- Overall/child/senior food insecurity estimates
- Food budget shortfall
- Average meal cost
- SNAP/WIC/school meal eligibility and participation proxies

Health:
- Diabetes, obesity, high blood pressure, poor physical health
- Disability and health-related social needs

Production and land:
- Farm count/acreage and agricultural sales where available
- Community gardens, urban farms, vacant/public land if local data available
- Food processing, aggregation, storage and distribution infrastructure

Resilience:
- Hurricane, flood, heat and other FEMA hazards
- Social vulnerability and community resilience
- Supply-chain critical infrastructure

### Derived signals

1. Food Access Gap Index — distance, income, vehicle access and retail availability.
2. Food Sovereignty Score — ability to access, afford, produce, distribute and govern food locally.
3. Nutrition-Health Burden — co-location of poor access and chronic disease prevalence.
4. Economic Leakage / Local Capture Opportunity — potential for local production, processing and purchasing to retain more value locally.
5. Production Opportunity Index — land, climate, workforce, infrastructure and market suitability for controlled-environment agriculture, community gardens or local food enterprises.
6. Food System Resilience Index — hazard exposure plus retail concentration, infrastructure redundancy and social vulnerability.
7. Intervention Priority Score — transparent weighted composite combining need, feasibility, impact and equity.
8. Public ROI Signal — scenario-based estimate of benefit from improved access, health-cost avoidance, local economic activity and reduced emergency disruption. Must label assumptions.

### Scoring methodology

Use transparent normalization and weighting:
- Convert each input to a 0-100 percentile within the selected geography.
- Orient indicators so higher is either need or capacity depending on the subscore.
- Publish weights and sensitivity analysis.
- Show original data beside derived scores.
- Never hide the evidence behind a black-box score.
- Include confidence/data-freshness flags.

Suggested MVP dimensions for Food Sovereignty Score:
- 25% access
- 20% affordability/economic need
- 20% health burden
- 15% production opportunity
- 10% distribution/infrastructure
- 10% resilience

This is a hackathon starting point, not a validated policy index. Label it as a prototype methodology.

## Product workflows

### Resident/community workflow

User selects neighborhood -> sees food access, costs, resources and resilience -> receives multilingual practical action plan: where to access food, how to participate in programs, what community assets exist, how to organize a garden/market/coop, whom to contact.

### Community organization workflow

User selects service area -> identifies high-need/high-opportunity tracts -> generates evidence pack for grant proposal -> gets intervention options, metrics and partnership list.

### City/county workflow

Planner compares neighborhoods -> tests interventions such as mobile market, community garden, hydroponic greenhouse, SNAP incentive, food-hub or transit improvement -> exports development plan with prioritized locations, stakeholders, metrics and implementation phases.

### State/economic-development workflow

State user compares counties -> identifies systemic gaps and investment zones -> links food sovereignty to quality of life, workforce stability, GDP-supporting local business activity, health-cost containment and resilience.

## MVP implementation plan

Phase 0 data:
- Load a representative Florida subset into Snowflake.
- Use census tract or county geometry depending on data availability.
- Ingest ACS, USDA SRAM/FARA, USDA Food Environment Atlas, CDC PLACES, FEMA NRI and SNAP retailers.
- Create raw, staged and feature-mart schemas.

Phase 1 app:
- Streamlit or React map dashboard.
- Geography selector, layer toggles and tract/county detail panel.
- Original data table plus normalized derived signals.
- Intervention comparison cards.

Phase 2 AI:
- Build deterministic evidence pack JSON for selected geography.
- Gemma generates stakeholder-specific narrative only from evidence pack.
- Include citations/field references in generated plan.
- Add hallucination guardrails: no invented numbers, uncertainty statements, source/date labels.

Phase 3 output:
- Exportable development plan PDF/Markdown.
- Optional presentation-ready policy brief.
- Future: public comment and collaborative proposal workflow.

## Key risks and guardrails

- Data vintages differ across sources; expose dates clearly.
- Composite scores can hide uncertainty; show underlying indicators.
- Local food is not inherently economically superior; use scenario analysis and avoid overclaiming ROI.
- Health relationships are associational; avoid causal or medical claims.
- AI output must be evidence-bound and reviewed by humans before public release.
- Privacy: use public aggregate data only in the hackathon.
- Equity: avoid labeling neighborhoods as deficient; frame around assets, investment need and structural barriers.

## Suggested hackathon story

"Every county has food data, but it is fragmented across federal atlases, health systems, retailer databases and hazard maps. Officials and community organizations are asked to write million-dollar plans from spreadsheets that do not talk to each other. NourishOS turns those fragmented public datasets into a living food-sovereignty map and evidence-bound development-plan generator, helping communities decide where to invest, what to build and how to measure impact."

## Suggested demo path

1. Open map of Florida/Miami-Dade.
2. Toggle Food Access Gap, Nutrition-Health Burden, Production Opportunity and Resilience layers.
3. Select one high-priority tract/county.
4. Show original indicators and derived scores side by side.
5. Click "Generate development plan".
6. Show a city-official plan and a community-facing English/Spanish summary.
7. Export a one-page proposal.
