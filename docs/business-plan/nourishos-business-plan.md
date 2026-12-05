# NourishOS Business Plan: Food Sovereignty Intelligence for Governments and Communities

## Executive Summary

![NourishOS system context](../../assets/diagrams/system-context.png)

*Figure 1 — NourishOS converts public evidence into coordinated community and economic-development action.*

NourishOS is a Food Sovereignty Intelligence Platform that turns fragmented public food-system data into a living geospatial map and evidence-bound development plans. It is built for the practical work of governments, community organizations and funders: deciding where food access is failing, what intervention makes sense, who must be coordinated, and how impact will be measured.

The problem is not a lack of data. USDA publishes food-access atlases, SNAP retailer data, Food Environment Atlas variables and household food-security statistics [1][3][5][11]. Feeding America estimates local food insecurity and meal costs [6][7][8]. CDC PLACES provides local health-burden estimates [9][10]. FEMA provides hazard and resilience data [16]. The problem is that these datasets are fragmented, differently geocoded, differently dated and rarely translated into a costed, stakeholder-specific plan. Officials are asked to write multimillion-dollar food, health, resilience and economic-development proposals from spreadsheets that do not talk to each other.

NourishOS solves this with a Snowflake-native data pipeline, transparent indicator engine, map-based decision support, intervention scenario builder and AI-assisted plan generator. A deterministic evidence pack is assembled for each geography; open Gemma models then produce stakeholder-specific narratives only from that evidence pack, with citations and uncertainty labels [27][28]. The product is not a generic chatbot. Its core asset is a trustworthy geospatial data model and a repeatable planning workflow.

The recommended commercial wedge is government and nonprofit pilot subscriptions plus implementation/data services, with later API licensing. The first market is Florida/Miami-Dade for the hackathon demonstration, while the architecture remains national. The venture should pursue paid pilots with cities, counties, food councils, community organizations and state agencies, supported by grant opportunities such as USDA NIFA Community Food Projects and AMS Local Food Promotion Program [20][21].

NourishOS is cost-conscious by design. The hackathon MVP can run close to zero cash cost using open data, Snowflake trial credits and open Gemma weights. Pilot costs are modest and dominated by data-engineering and community-engagement labor. Scale costs become material when the product adds compliance, support, sales and persistent cloud consumption. The venture should not claim guaranteed economic returns; it should make assumptions visible, label health relationships as associational, and present ROI as scenario-based [17][19].

## Problem

Food insecurity affected 13.7% of U.S. households in 2024 — 18.3 million households — including 8.3% with low food security and 5.4% with very low food security [1]. Among households with children, 9.1% experienced food insecurity among children or adults [1]. These are household conditions, but the causes and remedies are spatial, economic and institutional.

Food sovereignty is broader than food security. It is a community’s practical capacity to access, produce, distribute and govern affordable, nutritious, culturally appropriate food resiliently. That capacity depends on store access, transportation, income, language, disability, local production, land, infrastructure, hazard exposure and public coordination. No single federal atlas captures that full picture.

Government planners face four recurring failures:

1. **Data fragmentation.** USDA Food Access Research Atlas data, SNAP retailer locations, Food Environment Atlas variables, CDC PLACES health estimates, ACS demographics and FEMA risk data arrive at different geographies and vintages [3][5][9][11][14][16].
2. **Descriptive tools, not planning tools.** Existing atlases show patterns but do not produce prioritized, stakeholder-specific intervention plans.
3. **Weak grant and capital alignment.** Community organizations need evidence packs for proposals; governments need defensible prioritization and performance measures.
4. **Community exclusion.** Residents are often shown deficient maps rather than assets, options and actionable pathways. Multilingual, community-facing explanation is rare.

The policy context is favorable. USDA AMS notes that communities increasingly treat local food marketing as economic development, but rigorous assessment is limited by scarce local-food data [18]. Food insecurity is associated with higher healthcare expenditure — a 2019 study estimated $1,834 higher annual expenditures for food-insecure adults — but this is associational evidence, not a guaranteed savings claim [17]. NourishOS should use such evidence to frame public ROI scenarios, not to overpromise.

## Solution

NourishOS is a visual decision-support and planning system. It ingests public data into Snowflake, builds transparent indicators at census-tract and county levels, exposes original data beside derived scores, and generates plans for four audiences: residents, community organizations, city/county planners and state policymakers.

The core workflow is:

1. Select a neighborhood, county or service area.
2. View food access, affordability, health burden, production opportunity, infrastructure and resilience indicators.
3. Compare intervention options such as mobile markets, community gardens, controlled-environment agriculture, SNAP incentives, food hubs or transit improvements.
4. Generate an evidence pack with source fields, dates, confidence flags and assumptions.
5. Produce a government-facing development plan and a community-facing multilingual summary.
6. Export a proposal-ready brief with metrics, stakeholders and implementation phases.

NourishOS does not hide evidence behind a black-box score. It publishes weights, shows underlying indicators, includes sensitivity analysis and labels prototype methods. AI output is evidence-bound and human-reviewed before public release.

## Product Modules

| Module | Function | MVP priority |
|---|---|---|
| Data Foundation | Ingest ACS, USDA FARA/SRAM, Food Environment Atlas, CDC PLACES, SNAP retailers, FEMA NRI and local data into raw, staged and feature-mart schemas | Core |
| Indicator Engine | Build Food Access Gap Index, Food Sovereignty Score, Nutrition-Health Burden, Economic Leakage/Local Capture Opportunity, Production Opportunity Index, Resilience Index, Intervention Priority Score and Public ROI Signal | Core |
| Map and Explorer | Geography selector, layer toggles, tract/county detail panel, original data table and confidence flags | Core |
| Intervention Scenario Builder | Compare intervention options by need, feasibility, equity and impact; show assumptions | Core |
| Evidence-Bound Plan Generator | Create deterministic JSON evidence pack; Gemma generates stakeholder-specific narratives with field citations | Core |
| Community Companion | Plain-language, multilingual action summaries: where to access food, programs, community assets, organizing pathways and contacts | Core |
| Export and Collaboration | Markdown/PDF policy brief, one-page proposal and presentation-ready summary | Core |
| API and Embedding | License indicators and planning outputs to partners and existing government platforms | Later |

The MVP uses a transparent prototype methodology. A starting Food Sovereignty Score might weight access 25%, affordability/economic need 20%, health burden 20%, production opportunity 15%, distribution/infrastructure 10% and resilience 10%. This is a hackathon starting point, not a validated policy index. Every score must be shown beside source data and sensitivity checks.

## Customer Segments, Users, Buyers and Partners

| Segment | Primary users | Buyer or sponsor | Pain solved |
|---|---|---|---|
| City/county government | Planners, public health, economic development, emergency management | City/county budget, grants | Prioritize tracts, test interventions, export plans |
| Community organizations | Food councils, nonprofits, faith groups, community development groups | Nonprofit leadership, philanthropy, grants | Build grant evidence packs, coordinate partners, engage residents |
| State agencies | Food policy, health, agriculture, economic development | State program budgets, federal grants | Compare counties, identify investment zones, track outcomes |
| Funders and accelerators | Program officers, impact investors | Grants, pilot funding | Deploy measurable, evidence-bound pilots |
| Residents | Households, community leaders | Public-access channel, partner sponsorship | Understand options, assets and ways to act |

Partners should include county/city agencies, food councils, universities and GIS/data partners, community organizations, Snowflake and open-model ecosystems. The buyer is usually not “the public.” The buyer is a government or nonprofit with a planning mandate, grant deadline or reporting obligation. Residents are primary users and co-designers, not a monetized segment in the MVP.

## Value Proposition

For governments, NourishOS reduces the time and consultant cost of assembling food-system evidence, improves grant targeting and creates a defensible record of why an intervention was prioritized. It links food sovereignty to quality of life, workforce stability, local business activity and resilience — the outcomes that justify public investment.

For community organizations, NourishOS turns scattered data into a proposal-ready evidence pack and a partnership map. It helps them participate in government planning rather than react to it.

For funders, NourishOS offers a measurable pilot with clear KPIs, transparent assumptions and community-facing outputs. It supports grant compliance and learning.

For residents, NourishOS provides practical, multilingual pathways: where to access food, how to participate in programs, what community assets exist and how to organize a garden, market or cooperative.

The product’s economic framing must remain disciplined. Local-food economic multipliers are context-dependent [19]. Health-cost figures are associational [17]. NourishOS should present public ROI as a scenario range with visible assumptions, not as a guaranteed saving.

## Market and Policy Context

The market is public-sector and nonprofit planning, not consumer software. Demand is driven by federal food-security statistics, grant programs, health-cost pressure, disaster resilience and local economic-development mandates.

USDA’s Food Access Research Atlas provides machine-readable data and GIS services, including the SNAP-authorized Retailer Access Map using 2020 census tract polygons [3][4]. The Food Environment Atlas contains more than 300 variables at state and county levels with FIPS/GEOID identifiers [5]. Feeding America’s Map the Meal Gap estimates local food insecurity, federal program eligibility, food budget shortfall and meal costs using CPS-FSS, ACS and BLS inputs [6][7][8]. CDC PLACES provides model-based health estimates at county, place, tract and ZCTA levels [9][10]. These are credible inputs, but they are not an integrated planning system.

Policy pull is visible in USDA grant design. The Community Food Projects Competitive Grants Program has estimated total program funding of $4.8 million, awards from $25,000 to $400,000, and requires projects designed to become self-reliant while meeting food and nutrition security goals [20]. AMS Local Food Promotion Program funds planning projects from $25,000 to $100,000, implementation projects from $100,000 to $500,000 and turnkey projects from $50,000 to $100,000; eligible entities include local governments, nonprofits, food councils, economic development corporations and producer networks [21]. These programs require needs assessment, feasibility, coordination, performance measurement and evidence-backed implementation — exactly the work NourishOS supports.

## Competitive Landscape

| Tool or category | Strengths | Limits | NourishOS relationship |
|---|---|---|---|
| USDA atlases (Food Access Research Atlas, Food Environment Atlas) | Authoritative, machine-readable, national coverage, GIS services [3][4][5] | Fragmented, mostly descriptive, different vintages, not intervention planning | Ingest as core inputs; add integration and planning layer |
| Feeding America tools (Map the Meal Gap) | Local food-insecurity estimates, meal costs, program eligibility context [6][7][8] | Estimates, not a local intervention or coordination system | Use as evidence layer; combine with access, health and resilience |
| CDC PLACES | Local health outcomes and risk estimates; strong public-health credibility [9][10] | Health-focused; no food-system production, retail or intervention planning | Use for Nutrition-Health Burden and targeting |
| PolicyMap, Esri, custom GIS consulting | Broad GIS/data platforms; customization; enterprise credibility | Requires expertise; expensive custom work; plans not out-of-the-box | Partner or compete on food-sovereignty workflow, not generic GIS |
| NourishOS | Snowflake-native reproducible pipeline; transparent derived indicators; audience-specific plans; Gemma multilingual outputs; public ROI scenarios | Early-stage, prototype methodology, needs pilot validation and data partnerships | Focused wedge: food-sovereignty intelligence and implementation planning |

NourishOS should not pretend to replace authoritative federal data or enterprise GIS. Its differentiation is the workflow between data and decisions: a reproducible indicator pipeline, transparent scoring, intervention scenarios and evidence-bound plans for multiple audiences.

## Differentiation

1. **Snowflake-native, reproducible indicator pipeline.** Data is staged and modeled, not manually assembled in spreadsheets.
2. **Original and derived indicators exposed transparently.** Users see source values, dates, confidence flags and weights.
3. **Geospatial decision support rather than static reporting.** The product compares interventions and exports plans.
4. **Audience-specific plans.** City officials, community organizations and residents receive different outputs from the same evidence pack.
5. **Open Gemma models with guardrails.** Gemma 3 models support multilingual, structured output and long context; the 4B/12B/27B variants accept text and images and cover over 140 languages [27][28]. NourishOS uses them for explanation, not calculation.
6. **Public ROI and resilience framing.** The product connects food access to health-cost pressure, local economic activity and disaster continuity — with assumptions labeled.
7. **Community empowerment orientation.** Outputs emphasize assets, options and organizing pathways, not neighborhood deficit labels.

## Business Model

NourishOS should test several revenue options, then focus on the wedge that matches government procurement and grant cycles.

| Option | Description | Buyer | Trade-off |
|---|---|---|---|
| Grant-funded community deployments | Foundation or grant pays for a community pilot | Philanthropy, nonprofit, local government | Mission-aligned but limited recurring revenue |
| Government/nonprofit pilot subscriptions | Annual or pilot-term subscription for map, indicators, plans and support | City, county, food council, nonprofit | Recurring, but long sales cycles |
| Implementation and data services | Local data integration, scenario workshops, plan development, training | Government/nonprofit pilot buyer | Higher revenue near-term; must avoid endless custom work |
| API licensing | Embed indicators and planning outputs in partner platforms | GovTech, GIS, public-health platforms | Later-stage; requires stable data model and documentation |
| Premium modules | Resilience planning, grant evidence packs, public ROI scenarios | Existing subscribers | Upsell; must remain evidence-bound |

**Recommended wedge:** government/nonprofit pilot subscriptions + implementation/data services + later API licensing. The first pilots should be paid, even if modestly, to validate willingness to pay. Pricing should be set after pilot interviews and should cover cloud consumption, data-engineering support and community engagement. NourishOS should avoid exact public pricing until it has cost-to-serve data.

## Go-to-Market Strategy

The beachhead is Florida/Miami-Dade, where the hackathon demo can show tract-level food access, health burden, production opportunity and hurricane/flood resilience. The architecture remains national.

Go-to-market sequence:

1. **Hackathon to credibility.** Use a working Florida demo, clear visuals, a two-minute story and setup documentation.
2. **Partner-led discovery.** Recruit one city/county agency and one community organization as design partners. Focus on a live planning or grant deadline.
3. **Paid pilot.** Sell a scoped pilot with defined deliverables, KPIs and a path to renewal.
4. **Grant-aligned expansion.** Use pilot evidence to support USDA NIFA CFP or AMS LFPP applications with eligible partners [20][21].
5. **State and economic-development framing.** Position NourishOS as quality-of-life and GDP-supporting infrastructure: local food-business formation, supply-chain coordination, public-land use, health-cost containment and disaster resilience.
6. **API partnerships.** After two or three successful pilots, license indicators to GIS, public-health or GovTech partners.

Sales must be consultative. Government buyers need procurement fit, data-security answers, reference customers and clear deliverables. Community partners need co-design, fair compensation and control over how their neighborhoods are represented.

## Pilot Design

**Pilot shape:** a 90-day paid pilot with one local government or county agency and one community organization in Florida/Miami-Dade.

**Scope:**
- Ingest a focused set of public datasets for the pilot geography.
- Build tract/county indicators with visible source data and confidence flags.
- Configure the map, intervention comparison and evidence-pack generator.
- Produce government-facing development plans and community-facing multilingual summaries.
- Facilitate two stakeholder workshops: one technical, one community.
- Deliver an evaluation report with KPI results and recommendations.

**Pilot success criteria:**
- Data coverage for the agreed geography with documented refresh dates.
- At least three stakeholder-specific plans generated and reviewed.
- At least two community-facing summaries in English and Spanish.
- Documented time savings versus the partner’s current process.
- At least one grant, budget or planning document informed by NourishOS.
- Positive usability ratings from government and community users.
- No unlabeled AI-generated numbers; all outputs pass human review.

**Pilot guardrails:** use public aggregate data only; no individual-level privacy data; label prototype methods; avoid causal health claims; involve community reviewers; publish assumptions.

## Operations and Architecture

NourishOS uses Snowflake as the authoritative data system. Raw data lands in a raw schema; staged data is standardized to GEOID/FIPS; feature marts serve indicators and map layers. Snowflake supports geospatial analysis, Snowpark dataframes, Marketplace data and Streamlit in Snowflake [24]. Cortex Search can provide hybrid vector/keyword retrieval over Snowflake data, and Cortex offers vector embedding functions [25][26]. Gemma can run outside Snowflake where appropriate, using a deterministic evidence pack passed as structured JSON [27][28].

**Operational principles:**
- **Cost control:** auto-suspend warehouses, cache repeated queries, materialize feature marts, select only needed columns and separate hackathon, pilot and production workloads.
- **Data governance:** source dates, field-level lineage, confidence flags and versioned indicator definitions.
- **AI guardrails:** no free-form calculation; Gemma narrates only evidence-pack fields; citations and uncertainty statements are required; human review before public release.
- **Security:** least-privilege access, public aggregate data only in MVP, audit logs and clear retention policies.
- **Reliability:** refresh schedules by source; stale-data warnings; fallback to last validated feature mart.

## Impact Measurement

NourishOS should measure product use, planning influence and social-impact proxies. It should not claim direct attribution for food-insecurity or health outcomes without rigorous evaluation.

| Dimension | KPI or metric | Evidence source |
|---|---|---|
| Data coverage | Tracts/counties covered; source freshness; indicator completeness | Pipeline logs |
| Product use | Active pilot users; plans generated; exports; repeat sessions | Product analytics |
| Planning efficiency | Time saved versus baseline; cost avoided in plan assembly | Pilot interviews and time logs |
| Grant and capital alignment | Grant applications or budgets informed; public funds targeted | Partner reporting |
| Community empowerment | Multilingual summaries; community workshops; resident co-design participants | Pilot records |
| Equity reach | Residents in high-need tracts reached by plans; language access | ACS and plan outputs |
| Intervention pipeline | Sites prioritized; interventions compared; public land assessed | Plan records |
| Resilience | Hazard-exposed food-access areas identified; continuity options proposed | FEMA NRI and plan outputs |
| Outcome tracking | Food insecurity, access, health burden and business formation indicators tracked over time | Public datasets; partner data |

Social-impact metrics should include residents reached by community-facing plans, community organizations using evidence packs, local food businesses or gardens assessed, public land evaluated for food production and resilience plans adopted. These are contribution metrics, not proof of causality.

## Financial and Cost Model

NourishOS is a lean, service-enabled software venture. The largest early cost is skilled labor, not cloud infrastructure. The MVP should use open data, free trial credits and open Gemma weights. Snowflake trial accounts provide free evaluation usage, and pricing is consumption-based across storage, compute and transfer [22][23].

| Cost category | Hackathon | Pilot | Scale | Control |
|---|---|---|---|---|
| Cloud data platform | Near-zero with trial credits and limited workloads | Modest pay-per-use; capped warehouses | Material; persistent storage and compute | Auto-suspend, feature marts, workload separation |
| AI inference | Near-zero with local/open Gemma; small hosted inference if needed | Modest; batch plan generation | Material; caching and model routing | Evidence-pack batching; open weights; usage caps |
| Data engineering | Founder/team time | Significant; local data integration | High; dedicated data ops | Reusable connectors; prioritize datasets |
| Community engagement | Minimal | Modest stipends, workshops, translation | Program budget | Partner-led; fair compensation |
| Security/legal | Minimal | Modest review | Material; compliance and SLAs | Start with public aggregate data |
| Sales/support | Demo only | Founder-led | Dedicated support and sales | Paid pilots; avoid custom scope creep |

Revenue should be milestone-based: paid discovery, pilot subscription, implementation services and renewal. Gross margin should be protected by limiting custom data work, productizing connectors and using open models where quality permits. The venture should not publish exact prices until pilot cost-to-serve is measured.

## Funding Strategy

NourishOS should use non-dilutive funding to reach paid pilots, then raise accelerator or seed capital only when pilot evidence justifies it.

1. **Hackathon and credits.** Use Snowflake trial credits, open data and open Gemma to build the demo [22][27].
2. **Grant-aligned pilots.** Partner with eligible local governments, nonprofits and food councils for USDA NIFA CFP and AMS LFPP applications [20][21].
3. **Philanthropic and community funding.** Seek local foundations and food-system funders for community-facing deployments.
4. **Accelerators and impact investors.** Raise after pilot evidence, with metrics on time savings, grant influence and user adoption.
5. **Strategic partnerships.** Explore Snowflake, Gemma/open-model and GIS ecosystem partnerships for credits and distribution.

Funding applications should emphasize public ROI, quality-of-life and economic-development framing without overclaiming. NourishOS can help partners write stronger grants; it should not promise outcomes it cannot attribute.

## Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Data fragmentation and vintage mismatches | Publish source dates, lineage and confidence flags; version indicators |
| Composite scores hide uncertainty | Show underlying indicators, weights and sensitivity analysis |
| AI hallucination or invented numbers | Evidence-pack-only generation; citations; human review; no free-form calculation |
| Privacy concerns | Use public aggregate data only in MVP; no individual-level data |
| Overclaiming health or economic ROI | Label health relationships as associational; use scenario ranges and assumptions [17][19] |
| Long government sales cycles | Start with paid discovery and small pilots; partner with grant-ready organizations |
| Grant dependency | Pair grants with paid pilot subscriptions; track cost-to-serve |
| Competitive GIS platforms | Focus on food-sovereignty workflow and planning outputs, not generic mapping |
| Community distrust | Co-design with community partners; frame assets and investment need, not deficit labels |
| Cloud and AI cost creep | Auto-suspend, caching, batch inference, open models and usage caps |

## 18-Month Roadmap

![NourishOS implementation roadmap](../../assets/diagrams/implementation-roadmap.png)

*Figure 2 — Phased path from hackathon MVP to validated policy-grade platform.*

| Period | Priorities | Milestones |
|---|---|---|
| Months 0–3 | Hackathon MVP, Florida/Miami-Dade demo, partner discovery | Working map, indicator engine, evidence-pack plan export, two design partners identified |
| Months 3–6 | Pilot launch, data integration, community workshops | Paid pilot agreement, tract/county indicators, government and community outputs |
| Months 6–9 | Pilot evaluation, grant applications, product hardening | KPI report, at least one grant or budget informed, usability improvements |
| Months 9–12 | Second pilot, state-level framing, API design | Second partner, county comparison view, API specification |
| Months 12–18 | Expansion, API licensing, funding readiness | Two to three reference pilots, recurring pilot subscriptions, accelerator or seed readiness |

## Team and Venture Fit

NourishOS aligns with Bryan’s venture direction: sustainable automation, socioeconomic growth, government quality-of-life and GDP impact, mapping intelligence, AI-assisted decision support and community empowerment. The venture should be run by a lean team with four functions:

- **Product and partnerships:** Bryan anchors product vision, government/community relationships and pilot design.
- **Data engineering and GIS:** Snowflake pipelines, geospatial modeling, data lineage and indicator reproducibility.
- **Policy and community engagement:** food policy, grant alignment, multilingual communication and co-design.
- **AI and application engineering:** Gemma integration, evidence-pack guardrails, Streamlit/React interface and export workflows.

The team should add advisors in municipal planning, food policy, public health, economic development and community organizing. The venture’s credibility will come from disciplined evidence, community accountability and working pilots — not from inflated claims.

## Conclusion

NourishOS addresses a real public-sector workflow gap: communities have abundant food-system data but lack integrated, transparent and actionable intelligence. By combining Snowflake-native geospatial data engineering, transparent indicators, intervention scenarios and evidence-bound Gemma-generated plans, NourishOS can help governments and community organizations decide where to invest, what to build and how to measure impact.

The venture should start narrowly: Florida/Miami-Dade, one or two paid pilots, government and nonprofit users, and a focused set of indicators. It should prove time savings, grant alignment and community usefulness before expanding. The business model should combine pilot subscriptions, implementation services and later API licensing, supported by grant opportunities and strategic partnerships. If NourishOS executes with discipline, it can become durable public infrastructure for food sovereignty — connecting quality of life, economic development and public ROI without overpromising what data alone can deliver.

## References

1. USDA ERS, Key Statistics & Graphics. https://www.ers.usda.gov/topics/food-nutrition-assistance/food-security-in-the-us/key-statistics-graphics
2. USDA ERS, Household Food Security in the United States report. https://www.ers.usda.gov/publications/113622
3. USDA ERS, Food Access Research Atlas — Download the Data. https://ers.usda.gov/data-products/food-access-research-atlas/download-the-data
4. USDA ERS, Food Access Research Atlas — Overview. https://ers.usda.gov/data-products/food-access-research-atlas
5. USDA ERS, Food Environment Atlas — Data Access and Documentation Downloads. https://ers.usda.gov/data-products/food-environment-atlas/data-access-and-documentation-downloads
6. Feeding America, Map the Meal Gap — How We Got the Map Data. https://www.feedingamerica.org/research/map-the-meal-gap/how-we-got-the-map-data
7. Feeding America, Map the Meal Gap — By County. https://www.feedingamerica.org/research/map-the-meal-gap/by-county
8. Feeding America, Map the Meal Gap 2025 Report. https://feedingamerica.org/sites/default/files/2025-05/Map%20the%20Meal%20Gap%202025%20Report.pdf
9. CDC PLACES, Data Portal. https://www.cdc.gov/places/tools/data-portal.html
10. CDC PLACES, Census Tract Data — GIS-Friendly Format. https://data.cdc.gov/500-Cities-Places/PLACES-Census-Tract-Data-GIS-Friendly-Format-2025-/yjkw-uj5s
11. USDA SNAP Retailer Locator. https://www.fna.usda.gov/snap/retailer-locator
12. USDA SNAP Retailer Locator — Data. https://www.fna.usda.gov/snap/retailer-locator/data
13. USDA SNAP Retailer Location Data — Feature Service. https://services.arcgis.com/njFNhDsUCentVYJW/arcgis/rest/services/snap_retailer_location_data/FeatureServer/47
14. U.S. Census Bureau, ACS Data via API. https://www.census.gov/programs-surveys/acs/data/data-via-api.html
15. U.S. Census Bureau, ACS 5-Year Data. https://www.census.gov/data/developers/data%2Dsets/acs%2D5year.html
16. FEMA, National Risk Index Data. https://www.fema.gov/about/openfema/data-sets/national-risk-index-data
17. Preventing Chronic Disease, study on food insecurity and healthcare expenditures. https://pmc.ncbi.nlm.nih.gov/articles/PMC6741857/
18. USDA AMS, Economics of Local Food Systems Toolkit. https://www.ams.usda.gov/publications/content/economics-local-food-systems-toolkit-guide-community-discussions-assessments
19. Sustainability, systematic review of food relocalization multipliers. https://www.mdpi.com/2071-1050/12/9/3524
20. USDA NIFA, Community Food Projects Competitive Grants Program. https://www.nifa.usda.gov/grants/funding-opportunities/community-food-projects-competitive-grants-program
21. USDA AMS, Local Food Promotion Program. https://www.ams.usda.gov/services/grants/lfpp
22. Snowflake, Trial Account Documentation. https://docs.snowflake.com/en/user-guide/admin-trial-account
23. Snowflake, Pricing Options FAQ. https://www.snowflake.com/en/pricing-options/calculator/feedback-faqs/
24. Snowflake, Using Snowflake Cortex and Streamlit with Geospatial Data. https://www.snowflake.com/en/developers/guides/using-snowflake-cortex-and-streamlit-with-geospatial-data/
25. Snowflake, Cortex Search Overview. https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/cortex-search-overview
26. Snowflake, Cortex Vector Embeddings. https://docs.snowflake.com/en/user-guide/snowflake-cortex/vector-embeddings
27. Hugging Face, Gemma 3 release blog. https://huggingface.co/blog/gemma3
28. Google Developers Blog, Introducing Gemma 3. https://developers.googleblog.com/introducing-gemma3/
29. Hugging Face, Gemma 3 collection. https://huggingface.co/collections/google/gemma-3-release
