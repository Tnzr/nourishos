## Slide 1 — NourishOS — Food Sovereignty Intelligence Platform

**Tagline:** From fragmented food data to investable community plans.

- Food sovereignty is community capacity to access, produce, distribute and govern nutritious food.
- NourishOS converts fragmented public data into spatial intelligence and investable plans.
- Built on Snowflake; accelerated by open Gemma models.
- Demo: Florida/Miami-Dade; architecture national.
- From map layer to community and state development plan.

**Speaker notes:** Every community has food data. Almost none have a shared way to turn it into decisions. NourishOS is a food-sovereignty intelligence platform: it unifies public food, health, demographic and hazard data in Snowflake, exposes original values beside derived signals, and generates evidence-bound plans for residents, community organizations, cities, counties and states. Our tagline is simple: from fragmented food data to investable community plans. The demo focuses on Florida and Miami-Dade, but the architecture is national. This is not a chatbot. It is a visual decision-support system where the core asset is a trustworthy geospatial data model. Tonight we will show the map, the indicators, the plans and the public ROI logic.

**Visual direction:** Full-bleed Florida tract map fading into a split-screen plan card; title left, tagline right, Snowflake and Gemma badges bottom.

---

## Slide 2 — The Human and Policy Problem

- In 2024, 13.7% of U.S. households—18.3 million—were food insecure (USDA ERS).
- Food-insecure adults had $1,834 higher annual healthcare expenditures in a 2019 study.
- Officials allocate grants and programs without one shared neighborhood evidence base.
- Communities need agency, not just aid: access, affordability, production, resilience.
- Food sovereignty links quality of life, local economic growth and public ROI.

**Speaker notes:** Food insecurity is not an abstraction. In 2024, USDA ERS found 13.7% of U.S. households—18.3 million—were food insecure at some time during the year. That means a family juggling rent, fuel and groceries is making tradeoffs that show up later in health costs and lost productivity. A 2019 study associated food insecurity with $1,834 higher annual healthcare expenditures per food-insecure adult. But local officials are asked to allocate grants, programs and land without one shared neighborhood evidence base. Food sovereignty gives us a broader frame: access, affordability, production, distribution and governance. NourishOS connects that human condition to the policy decisions that can change it.

**Visual direction:** Split frame: a household budget table on left, county grant spreadsheet on right, USDA statistic as one large number.

---

## Slide 3 — Fragmented Data, Disconnected Decisions

- Authoritative data exists: USDA atlases, CDC PLACES, Census ACS, FEMA NRI, SNAP retailers.
- Fragmented formats, geographies, vintages and vocabularies mean spreadsheets do not talk.
- Static atlases describe conditions but rarely produce prioritized interventions or plans.
- Broad GIS platforms require scarce expertise and lack food-sovereignty workflows.
- Result: duplicated analysis, weak grant evidence, missed investment and equity gaps.

**Speaker notes:** The data exists. USDA publishes food-access atlases, the Food Environment Atlas and SNAP retailer locations. Census provides tract-level income, vehicle access and language. CDC PLACES adds chronic disease. FEMA adds hazard risk. The problem is fragmentation: different formats, geographies, vintages and vocabularies. A county planner opens six tabs, exports four CSVs, and still cannot see which tracts need which intervention. Static atlases describe conditions but rarely produce prioritized plans. Broad GIS platforms are powerful but demand scarce expertise and do not ship food-sovereignty workflows. The result is duplicated analysis, weak grant evidence and missed investment. NourishOS starts by fixing the data model, not by adding another chat box.

**Visual direction:** A wall of six messy data tabs funnels into one GEOID-keyed map; label formats, geographies and vintages as friction points.

---

## Slide 4 — The Solution: A Decision-Support System

- NourishOS is a Snowflake-native food-sovereignty intelligence and planning platform.
- Unifies public data into tract/county layers with original values and transparent signals.
- Generates stakeholder-specific development plans from deterministic evidence packs.
- Gemma writes multilingual, citation-bound narratives—not open-ended chatbot answers.
- Ships map, indicator panel, intervention cards and exportable policy briefs.

**Speaker notes:** NourishOS is a Snowflake-native intelligence and planning platform. We ingest authoritative public data, normalize it by census tract and county, and publish original indicators beside derived signals. A user selects a geography, toggles map layers, and sees why a score is high or low. Then they generate a stakeholder-specific plan: a resident action guide, a community-organization grant evidence pack, a city intervention plan, or a state investment brief. Gemma 3 4B IT writes only from a deterministic evidence pack, so every narrative is citation-bound and human-reviewable. The platform ships with maps, intervention cards and exportable briefs. It is designed for the real workflow: decide where to invest, what to build, who owns it and how to measure impact.

**Visual direction:** Product UI hero: map center, layer toggles left, original-vs-derived panel right, and a prominent “Generate development plan” action.

---

## Slide 5 — Map Intelligence Demo

- Open Florida/Miami-Dade; toggle Food Access Gap, Nutrition-Health Burden, Production Opportunity, Resilience.
- Click a tract: see SNAP retailer distance, meal cost, chronic disease, hazard risk.
- Original data sits beside derived scores, confidence flags and vintage dates.
- Compare intervention cards: mobile market, garden, food hub, SNAP incentive, transit fix.
- Export a one-page brief for a city planner or community coalition.

**Speaker notes:** Here is the demo path. We open Florida and Miami-Dade. The base map shows tracts, SNAP retailers, food access, chronic disease and hazard risk. We toggle the Food Access Gap layer, then Nutrition-Health Burden, Production Opportunity and Resilience. We click one high-priority tract. The detail panel shows original values: distance to retailer, meal cost, vehicle access, diabetes prevalence, flood risk. Beside them are derived scores with confidence and vintage flags. We compare intervention cards—mobile market, community garden, food hub, SNAP incentive, transit improvement. Then we generate a city-official plan and a community-facing English/Spanish summary. Finally, we export a one-page proposal. The point is not a pretty map. The point is a defensible decision.

**Visual direction:** Four-frame demo storyboard: state map, layer toggles, tract detail with original data beside derived scores, and generated plan export.

---

## Slide 6 — Derived Indicator System

- Food Access Gap Index combines distance, income, vehicle access and retailer density.
- Food Sovereignty Score weights access, affordability, health, production, distribution, resilience.
- Nutrition-Health Burden overlays poor access and chronic disease prevalence.
- Economic Leakage and Production Opportunity reveal local capture and build options.
- Every score exposes inputs, weights, sensitivity and freshness—no black boxes.

**Speaker notes:** Our derived indicators are deliberately transparent. The Food Access Gap Index combines distance, income, vehicle access and retailer density. The Food Sovereignty Score weights access, affordability, health burden, production opportunity, distribution and resilience. For the hackathon prototype we use 25% access, 20% affordability, 20% health, 15% production, 10% distribution and 10% resilience. Those weights are published, not hidden. Every input is percentile-normalized within the selected geography, oriented so higher means more need or more capacity depending on the subscore. We show sensitivity analysis and data-freshness flags. We also compute Nutrition-Health Burden, Economic Leakage, Production Opportunity and Resilience. Judges and planners can challenge the method because the evidence is on the screen. That is how you earn trust for public investment.

**Visual direction:** Stacked indicator cards with visible weights; a transparency drawer shows inputs, normalization, sensitivity and freshness flags.

---

## Slide 7 — Actionable Plans by Stakeholder

- Resident plan: nearby food, program enrollment, garden/co-op steps, contacts, English/Spanish.
- Community organization plan: target tracts, evidence pack, partners, metrics for grant applications.
- City/county plan: prioritized sites, intervention phases, budgets, owners, performance indicators.
- State plan: county investment zones linked to workforce, health-cost containment and resilience.
- All plans are evidence-bound, human-reviewed and exportable as Markdown or PDF.

**Speaker notes:** The output is not one generic report. Residents get practical steps: where to access food, how to enroll in programs, how to start a garden or co-op, and whom to contact—in English and Spanish. Community organizations get target tracts, an evidence pack, partner lists and metrics for grant applications. City and county planners get prioritized sites, intervention phases, budget ranges, owners and performance indicators. State policymakers get county investment zones linked to workforce stability, health-cost containment and disaster resilience. Every plan is generated from the same evidence pack, so the resident summary and the state brief cannot contradict each other. Human review is required before public release. The export is Markdown or PDF, ready for a council packet or a grant portal.

**Visual direction:** Four vertical plan cards—resident, community organization, city/county, state—all fed by one shared evidence pack in the center.

---

## Slide 8 — Snowflake + Gemma Architecture

- Ingest USDA, Census, CDC, FEMA and SNAP data into Snowflake RAW.
- Snowpark and SQL transforms build STAGED, FEATURES and APP views with GEOID keys.
- React + TypeScript renders the hosted decision surface; FastAPI serves governed evidence and GeoJSON.
- Evidence pack JSON constrains Gemma 3 4B IT to cited, multilingual plans.
- Cortex Search retrieves source context; exports flow to PDF/Markdown.

```mermaid
flowchart LR
  A[USDA FARA/SRAM<br/>Food Environment Atlas] --> R[(Snowflake RAW)]
  B[Census ACS] --> R
  C[CDC PLACES] --> R
  D[FEMA NRI] --> R
  E[SNAP Retailers] --> R
  R --> S[STAGED<br/>normalize GEOID + vintage]
  S --> F[FEATURES<br/>original + derived indicators]
  F --> V[APP<br/>serving views + governance metadata]
  V --> API[FastAPI evidence service<br/>GeoJSON + indicator APIs]
  API --> G[React + TypeScript<br/>map layers + detail panel]
  F --> H[Evidence Pack JSON<br/>values, ranks, sources, caveats]
  H --> I[Gemma 3 4B IT<br/>stakeholder narratives]
  F --> J[Cortex Search<br/>source retrieval]
  J --> I
  I --> K[Plans & briefs<br/>resident/community/city/state]
  G --> K
```

**Speaker notes:** The architecture is intentionally boring where it matters. Snowflake is the authoritative system: RAW, STAGED, FEATURES, APP and META schemas keyed by GEOID and vintage. USDA, Census, CDC, FEMA and SNAP retailer data land in RAW. Snowpark and SQL transforms normalize geography and build features. FastAPI exposes governed evidence, GeoJSON and plan endpoints; the React + TypeScript frontend renders the hosted map and detail panels. Streamlit remains only a rapid fallback path. For AI, we build a deterministic evidence pack JSON with values, ranks, sources and caveats. Gemma 3 4B IT receives only that pack and writes stakeholder narratives. Cortex Search retrieves source context. The model cannot invent numbers because the evidence pack is the only numeric source. Plans export to Markdown or PDF. This keeps the demo reproducible and the AI auditable. Snowflake stores and governs the data; FastAPI serves it; React makes it usable; Gemma explains it.

**Visual direction:** Use the Mermaid diagram as the hero; highlight Snowflake as the governed source of truth, Gemma as the constrained narrative layer, and the evidence pack as the guardrail.

---

## Slide 9 — Public ROI and Impact

- Quality of life: less hunger, lower travel/cost burden, stronger household stability.
- Economic development: local food enterprise, supply-chain coordination, public-land use, retained spending.
- Public ROI: better grant targeting, health-cost avoidance, disaster resilience, accountable capital.
- Scenario ROI is transparent: assumptions, ranges and sensitivity—never guaranteed savings.
- Health-cost association is labeled associational, not causal or medical advice.

**Speaker notes:** Public ROI has to be honest. We frame three outcomes. Quality of life: reduced hunger, lower travel and cost burden, stronger household stability. Economic development: local food-business formation, supply-chain coordination, better use of public land, retained food spending. Public ROI: better grant targeting, health-cost avoidance, disaster resilience and more accountable capital allocation. We do not claim NourishOS directly saves $1,834 per person. That 2019 study shows association, not causation. Instead, we present scenario ranges with assumptions and sensitivity. A planner can compare a mobile market, a garden and a food hub by cost, reach, feasibility and resilience. That transparency is the product. It helps funders compare applications and helps communities challenge weak proposals.

**Visual direction:** Three-column impact chain—quality of life, economic development, public ROI—with scenario range bars, not single guaranteed savings numbers.

---

## Slide 10 — Business Model and Pilots

- Buyer: city/county food policy, economic development, public health, nonprofits, food councils.
- Pilot: Miami-Dade food-sovereignty map plus three prioritized development plans in 90 days.
- Revenue: annual SaaS, implementation, grant-writing support, scenario analysis, state licenses.
- Market pull: NIFA Community Food Projects awards up to $400K; LFPP funds plans.
- Pilot success: plans adopted, grants submitted, sites funded, time-to-evidence reduced.

**Speaker notes:** The buyer is already looking for this. City and county food policy offices, economic development departments, public health agencies, food councils and nonprofits all need needs assessments, feasibility studies, coordination and performance measurement. NIFA's Community Food Projects program has about $4.8 million in estimated total funding, with awards up to $400,000. USDA AMS Local Food Promotion Program funds planning and implementation projects. Those programs demand exactly what NourishOS produces: evidence-backed plans with metrics. Our pilot is a 90-day Miami-Dade engagement: one food-sovereignty map, three prioritized development plans, one grant submission and baseline metrics. Revenue comes from annual SaaS, implementation, grant-writing support and state licenses. Success is measured by plans adopted, grants submitted, sites funded and time-to-evidence reduced.

**Visual direction:** 90-day pilot timeline surrounded by buyer segments; grant windows shown as small tags, with pilot success metrics along the bottom.

---

## Slide 11 — Roadmap and Asks

- Now: documentation and implementation specifications complete; Florida demo build in progress.
- 30 days: validate indicators with a county food council and community partners.
- 90 days: Miami-Dade pilot, three plans, grant submission, baseline metrics.
- Asks: Snowflake credits, Gemma inference, public-data partners, pilot host, policy mentors.
- Next: national tract-level coverage, collaborative proposals, public-comment workflow.

**Speaker notes:** We are pitching a focused implementation path, not a vague concept. The documentation, data contracts, Snowflake architecture, Gemma guardrails and multi-agent build plan are complete; the Florida demo is the immediate implementation milestone. The next 30 days are validation with a county food council and community partners. The 90-day pilot turns the demo into three real plans and a grant submission. To get there we need Snowflake credits, Gemma inference, public-data partners, a pilot host and policy mentors. After the pilot, we expand to national tract-level coverage, collaborative proposals and a public-comment workflow. The roadmap is staged because trust is staged. We prove the method in one county, document it, and then scale the same reproducible pipeline. That is how a hackathon project becomes public infrastructure.

**Visual direction:** Three-horizon roadmap—now, 30 days, 90 days—with asks displayed as five partner icons and a national-scale horizon line.

---

## Slide 12 — Team and Closing

- Team roles: geospatial data engineering, public-sector product, community partnerships, applied AI.
- Built for reproducibility: starter repo, Snowflake, open Gemma, documented setup.
- What we need tonight: pilot partner, data steward, technical mentor, impact funder.
- NourishOS turns public data into visible, evidence-bound, investable food-sovereignty decisions.
- Closing: food sovereignty is not a dashboard; it is a decision we can map, fund and measure.

**Speaker notes:** NourishOS is built by a cross-functional team: geospatial data engineering, public-sector product, community partnerships and applied AI. We built on the hackathon starter repo, Snowflake and open Gemma models, with setup documentation so judges and mentors can reproduce the demo. What we need tonight is a pilot partner, a data steward, a technical mentor and an impact funder. But the bigger point is this: food sovereignty is not a dashboard. It is a decision about where a community invests, what it builds and who governs the benefit. NourishOS makes that decision visible, evidence-bound and investable. From fragmented food data to investable community plans. Let’s map the next one together.

**Visual direction:** Team role labels arranged around a map table; closing line full-width in bold, with the tagline returning beneath it.
