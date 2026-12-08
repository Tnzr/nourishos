## Slide 1 — NourishOS — Food Sovereignty Intelligence Platform

**Tagline:** From fragmented food data to investable community plans.

- NourishOS is a need-based strategic economic-development network for food sovereignty.
- Converts fragmented public data into tract intelligence, qualified leads and coordinated action.
- Demo: 706 real Miami-Dade census tracts in a React + FastAPI decision surface.
- Generates review-gated outreach packets, petitions and QR flyers personalized to local evidence.
- Snowflake-ready architecture; AI narratives are evidence-bound and provenance-labeled.

**Speaker notes:** Every community has food data, but very few have a shared way to turn it into coordinated development action. NourishOS is a need-based strategic economic-development network for food sovereignty: it maps evidence, ranks where need meets local production opportunity, and converts that intelligence into reviewable plans, outreach packets, petitions and QR-coded community flyers. The hackathon demo uses 706 real Miami-Dade census tracts in a React and FastAPI decision surface. Snowflake provides the target governance architecture; AI narration is constrained to evidence packs and labeled by provenance.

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

- NourishOS is a need-based strategic economic-development network for food sovereignty.
- Unifies public tract data with original values, transparent derived signals and uncertainty flags.
- Ranks economic-development leads where unmet need meets local production opportunity.
- Generates investment theses, stakeholder plans, outreach drafts, petitions and QR flyers.
- Keeps human review as the control point before contact, distribution or petition submission.

**Speaker notes:** NourishOS is not just a dashboard. It is a decision-support network that moves from evidence to coordinated action. The platform unifies tract-level public data, exposes original indicators beside transparent derived signals, and ranks leads where unmet need meets local production opportunity. For each lead it generates an investment thesis, costed intervention scenarios, stakeholder plans, outreach drafts, petition copy and a personalized QR flyer. The system deliberately stops at reviewable artifacts: humans verify targets and approve any public outreach.

**Visual direction:** Product UI hero: map center, layer toggles left, original-vs-derived panel right, and a prominent “Generate development plan” action.

---

## Slide 5 — Map Intelligence Demo

- Explore 706 real Miami-Dade census tracts across seven transparent derived layers.
- Click or search a tract: original indicators sit beside normalized scores, vintages and missing-data flags.
- Development leads rank where food-access, affordability and health need meet production opportunity.
- Open an outreach packet: thesis, benefit-cost screen, seeded targets, petition and QR flyer.
- Demo mode is honestly labeled when using the frozen public-data extract rather than live Snowflake.

**Speaker notes:** The demo starts with 706 real Miami-Dade census tracts. A planner can toggle food-access gap, affordability need, nutrition-health burden, production opportunity, resilience risk, food sovereignty and intervention priority. Selecting a tract shows original indicators beside normalized scores, source vintages and missing-data flags. The development-leads view ranks where need meets production opportunity. Opening a lead reveals the agentic workflow: investment thesis, scenario comparison, seeded institutional targets, outreach draft, petition and QR flyer. The UI labels frozen-extract demo mode honestly when live Snowflake is unavailable.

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

## Slide 7 — Lead Qualification, Outreach and Community Intake

- Lead qualification ranks need, opportunity, population and illustrative benefit-cost fit.
- Investment theses compare garden, mobile-market and controlled-environment workforce pilots.
- Seeded targets span economic-development offices, planners, NGOs, funders and community networks.
- Artifacts include outreach email/call copy, petition draft, deep link and personalized QR flyer.
- No autonomous contacting or petition submission: verification and approval stay human.

**Speaker notes:** This is the network effect. NourishOS qualifies leads using need, opportunity, population and transparent benefit-cost screening. It compares bounded intervention scenarios and identifies seeded economic-development institutions, planners, NGOs, funders and community organizer networks. The output is not a black-box automation: it is a reviewable packet containing outreach copy, a petition draft, a deep link and a personalized QR-coded flyer. That design lets residents, nonprofits and officials coordinate around the same evidence without surrendering human control.

**Visual direction:** Four vertical plan cards—resident, community organization, city/county, state—all fed by one shared evidence pack in the center.

---

## Slide 8 — Snowflake-Ready Evidence Architecture

- React + TypeScript + MapLibre frontend; Python FastAPI evidence, lead, plan and outreach APIs.
- Snowflake medallion design governs RAW, FEATURES, APP and metadata layers when configured.
- Hackathon demo uses a frozen real-data extract produced by the same pipeline when live access is blocked.
- Evidence-pack JSON constrains optional Gemma/Hugging Face narratives; fallback is explicitly labeled.
- Public data sources include USDA, Census/ACS, CDC PLACES, FEMA NRI and tract geometry.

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
  V --> G[Streamlit in Snowflake<br/>map layers + detail panel]
  F --> H[Evidence Pack JSON<br/>values, ranks, sources, caveats]
  H --> I[Gemma 3 4B IT<br/>stakeholder narratives]
  F --> J[Cortex Search<br/>source retrieval]
  J --> I
  I --> K[Plans & briefs<br/>resident/community/city/state]
  G --> K
```

**Speaker notes:** The implemented hackathon architecture uses a React, TypeScript and MapLibre frontend with a Python FastAPI backend serving evidence, GeoJSON, leads, plans and outreach packets. Snowflake remains the target system of record through a medallion design: RAW, FEATURES, APP and metadata. Because the supplied hackathon token was blocked by Snowflake network policy, the demo runs from a frozen real-data extract produced by the same pipeline and labels that mode clearly. AI narratives are constrained to evidence-pack JSON; if Gemma inference is unavailable, the deterministic fallback is labeled rather than disguised.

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

- Now: interactive Miami-Dade MVP complete; map, evidence, leads, outreach and narrated demo merged.
- 30 days: validate indicators and outreach workflow with community and public-sector reviewers.
- 90 days: live Snowflake pilot, three funded-plans pipeline, baseline metrics and partner governance.
- Asks: policy-compliant Snowflake access, pilot host, verified institutional data, community reviewers.
- Next: Florida expansion, national tract coverage, collaborative proposals and public-comment workflow.

**Speaker notes:** The hackathon milestone is no longer a concept: the interactive Miami-Dade MVP is implemented with map intelligence, tract evidence, lead ranking, outreach packets and a narrated demo. The next 30 days should validate indicators and the outreach workflow with community and public-sector reviewers. The 90-day pilot connects policy-compliant Snowflake access, produces three real development plans, and establishes baseline metrics. Our asks are a pilot host, verified institutional data, community reviewers and least-privilege Snowflake access.

**Visual direction:** Three-horizon roadmap—now, 30 days, 90 days—with asks displayed as five partner icons and a national-scale horizon line.

---

## Slide 12 — Team and Closing

- Team roles: geospatial data engineering, public-sector product, community partnerships, applied AI.
- Built for reproducibility: public data, React/FastAPI, Snowflake-ready contracts and documented fallback.
- What we need next: pilot partner, data steward, verified outreach network, impact funder.
- NourishOS turns public data into visible, evidence-bound, investable food-sovereignty decisions.
- Closing: food sovereignty is not a dashboard; it is a development network we can map, fund and measure.

**Speaker notes:** NourishOS combines geospatial data engineering, public-sector product design, community partnership and applied AI. It is built for reproducibility with public data, a React and FastAPI implementation, Snowflake-ready contracts and a documented fallback mode. What we need next is a pilot partner, a data steward, verified outreach-network participation and an impact funder. Food sovereignty is not just a dashboard. It is a development network we can map, fund and measure.

**Visual direction:** Team role labels arranged around a map table; closing line full-width in bold, with the tagline returning beneath it.
