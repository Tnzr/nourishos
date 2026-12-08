# NourishOS: A Food Sovereignty Intelligence Platform for Community Resilience and Economic Development

**White Paper — Prototype Methodology, Architecture, and Validation Plan**

Version 1.0 · Prepared for government officials, economic development leaders, food-system nonprofits, research collaborators, and hackathon evaluators

---

## Abstract

American communities are not short of food-system data. They are short of ways to turn fragmented federal atlases, health surveillance estimates, retailer registries, and hazard models into decisions. NourishOS is a Food Sovereignty Intelligence Platform that consolidates public food-system data into a Snowflake-native geospatial model, derives transparent neighborhood- and county-level indicators, and generates evidence-bound development plans for residents, community organizations, and public officials. This paper describes the platform's conceptual definition of food sovereignty, its indicator and scoring methodology, its Snowflake-centered architecture, the constrained role of open Gemma models in narrative generation, and a validation plan. We argue that measurable food-sovereignty intelligence can support local economic activity, quality of life, health-cost containment, and disaster resilience — while insisting that these relationships are largely associational and that the composite index presented here is a **prototype methodology requiring empirical validation** before policy use.

---

## Executive Summary

![NourishOS system context](../../assets/diagrams/system-context.png)

*Figure 1 — System context: public evidence enters NourishOS, derived intelligence is produced, and stakeholder-specific action outputs emerge.*

In 2024, 13.7 percent of U.S. households — 18.3 million — were food insecure at some time during the year, including 5.4 percent with very low food security [1][2]. The public response to this condition is planned largely from spreadsheets that do not interoperate: the USDA Food Access Research Atlas describes retail geography [3][4], the Food Environment Atlas carries more than 300 county-level variables [5], Feeding America models local food insecurity and meal costs [6][7][8], CDC PLACES estimates chronic disease burden [9][10], the SNAP Retailer Locator records store-level participation [11][12][13], the Census provides demographic and economic context [14][15], and FEMA quantifies hazard exposure [16]. Each source is authoritative. None of them produces a plan.

NourishOS addresses that gap with four claims:

1. **Derived indicators are the product, not the raw data.** The platform computes eight signals — including a Food Access Gap Index, a Nutrition–Health Burden measure, a Production Opportunity Index, a Food System Resilience Index, and a composite Food Sovereignty Score — each published alongside the original inputs that produced it.
2. **Mapping is the interface to planning, not a reporting artifact.** Users toggle layers, compare geographies, test intervention scenarios, and export a phased development plan with locations, stakeholders, metrics, and sequencing.
3. **Large language models belong downstream of the data model.** Open Gemma 3 models receive a deterministic, structured evidence pack and generate audience-specific narrative — never numbers, never new facts [27][28][29].
4. **Economic and fiscal framing must be honest.** Food sovereignty plausibly supports local business formation, workforce stability, health-cost containment, and disaster continuity, but the evidence base is context-dependent and largely associational [17][19]. NourishOS presents return-on-investment as a labeled scenario, not a forecast.

The hackathon prototype demonstrates the full path on Florida and Miami-Dade County data while preserving a national architecture. The composite index is explicitly a v1 prototype: weights are published, sensitivity analysis is required, and no score is displayed without its underlying evidence and a data-freshness flag.

---

## 1. Problem Statement

### 1.1 The measurement gap

Food insecurity in the United States is measured with reasonable rigor and reported at a national scale. The USDA Economic Research Service reports that 86.3 percent of households were food secure in 2024, while 13.7 percent were food insecure, 8.3 percent had low food security, and 5.4 percent had very low food security; among households with children, 9.1 percent experienced food insecurity affecting children or adults [1][2]. Food-insecure households are those uncertain of having, or unable to acquire, enough food because of insufficient money or other resources [1].

Below the national scale, measurement becomes modeled, fragmented, and slow. The Food Access Research Atlas — now incorporating the SNAP-authorized Retailer Access Map and Large Retailer Access Map, distributed as machine-readable files and GIS services on 2020 census tract polygons — identifies neighborhoods where distance and transportation barriers may constrain retail access [3][4]. The Food Environment Atlas supplies over 300 state- and county-level variables keyed to FIPS and GEOID identifiers, spanning store access, assistance participation, prices, local food infrastructure, demographics, and health context [5]. Map the Meal Gap estimates food insecurity for overall populations, children, older adults, and selected racial and ethnic groups, along with federal program eligibility, weekly food budget shortfall, annualized shortfall, and average meal cost — using state-level coefficient estimation applied to counties and congressional districts, drawing on CPS-FSS, ACS, and BLS inputs [6][7][8].

These are strong instruments. They are not a system. A county planner attempting to site a food hub must reconcile tract polygons, county-level health estimates, store-level authorization records, and hazard exposure — four different geographies, four different vintages, four different access methods.

### 1.2 The planning gap

The consequence is that planning capacity is unevenly distributed. Well-resourced jurisdictions hire consultants to assemble bespoke analyses. Under-resourced jurisdictions write grant applications from national statistics and anecdote. USDA's Agricultural Marketing Service notes that communities increasingly treat local food marketing expansion as an economic development strategy, but that many efforts lack rigorous assessment because local-food data are scarce [18]. That is a measurement failure with direct fiscal consequences: federal programs such as the Community Food Projects Competitive Grants Program (approximately $4.8 million in total program funding, awards from $25,000 to $400,000) and the Local Food Promotion Program (planning projects $25,000–$100,000; implementation projects $100,000–$500,000; turnkey projects $50,000–$100,000) require needs assessment, feasibility analysis, coordination design, and performance measurement from applicants [20][21]. The demand for evidence-backed plans is real and funded; the supply of tools that produce them is thin.

### 1.3 The accountability gap

When a composite score is produced behind a proprietary model, communities cannot contest it, and officials cannot defend it. NourishOS is designed on the opposite principle: original data are displayed beside derived scores, weights are published, and every generated narrative carries field-level references back to the warehouse.

---

## 2. Food Sovereignty as an Operational Construct

Food security is a household condition: reliable access to enough food for an active, healthy life. Food sovereignty is broader and more structural — the practical capacity of a community to **access, produce, distribute, and govern** affordable, nutritious, culturally appropriate food in a resilient way.

NourishOS operationalizes that definition into five measurable capacities:

| Capacity | Operational question | Illustrative measurement |
|---|---|---|
| Access | Can residents physically reach affordable, nutritious food? | Store density, distance to nearest full-line retailer, vehicle access, SNAP retailer mix [3][11][14] |
| Affordability | Can residents afford it without destabilizing the household? | Poverty and deep poverty rates, food budget shortfall, average meal cost, assistance eligibility [6][14] |
| Production | Can the community produce food locally? | Farm count and acreage, agricultural sales, community gardens, urban farms, vacant and public land [5] |
| Distribution | Can local food move, aggregate, and be stored? | Processing, aggregation, storage, and distribution infrastructure; food-hub presence; retail concentration [5] |
| Governance & resilience | Can the community plan, coordinate, and continue operating under stress? | Hazard exposure, social vulnerability, community resilience, institutional capacity [16] |

This framing carries a normative commitment. A community with high need is not a deficient community; it is a community facing structural barriers with existing assets. NourishOS therefore presents opportunity and capacity layers with equal prominence to need layers, and its language is reviewed for deficit framing.

---

## 3. Evidence Base

![NourishOS data pipeline](../../assets/diagrams/data-pipeline.png)

*Figure 2 — Data pipeline from public source acquisition through governed Snowflake feature serving.*

### 3.1 Distribution of need

National food insecurity is not evenly distributed across geography, income, race, ethnicity, disability status, or household composition, and Map the Meal Gap's disaggregation by income band and racial or ethnic group makes that visible at county and congressional-district resolution [6][7][8]. Any planning tool must operate at the disaggregation level at which inequity actually appears — which in practice means census tract, not state.

### 3.2 Health burden and cost

CDC PLACES provides model-based estimates of chronic disease, health-risk behaviors, disability, health status, and health-related social needs at county, place, census tract, and ZCTA levels, explicitly to support targeted public-health intervention and resource allocation [9][10]. A 2019 study in *Preventing Chronic Disease* estimated that food-insecure adults incurred annual healthcare expenditures $1,834 higher than food-secure adults, with a median state-level annual healthcare cost associated with food insecurity of $687 million and a median county-level cost of $4.433 million [17].

That figure is policy-relevant and frequently overused. It is an **association**, not a causal estimate of savings achievable through any specific intervention, and NourishOS does not claim that its recommendations generate that amount. The platform uses such estimates only as an upper-bound framing device inside labeled scenarios.

### 3.3 Local food economies

USDA AMS explicitly links local food marketing expansion to economic development strategy while noting the assessment gap created by scarce local data [18]. A systematic review of food relocalization multipliers cautions that local-food economic claims are strongly context-dependent [19]. NourishOS therefore treats local capture and multiplier effects as scenario parameters the user can inspect and change, not as embedded assumptions.

### 3.4 Why existing tools are insufficient

USDA atlases are authoritative but fragmented and largely descriptive. CDC PLACES is health-focused and not an intervention planning system. Map the Meal Gap explains food insecurity rather than designing responses to it. Commercial GIS and data platforms provide broad capability but require specialist expertise and do not emit food-sovereignty development plans out of the box; integrated academic mapping resources have demonstrated the value of the approach but are not durable public infrastructure. NourishOS's differentiation is specific: a Snowflake-native reproducible pipeline, transparently published original and derived indicators, geospatial decision support rather than static reporting, audience-specific plans generated under evidence constraints, intervention scenario comparison, and paired community-facing and government-facing outputs.

---

## 4. Indicator Framework

![Food sovereignty indicator framework](../../assets/diagrams/indicator-framework.png)

*Figure 3 — Conceptual indicator framework linking original evidence domains to the composite Food Sovereignty Score.*

### 4.1 Input layers

Six domains are ingested at tract or county resolution depending on native availability:

- **Food access and retail:** SNAP-authorized retailer locations and store types, large-retailer access measures, grocery and superstore density and distance, farmers markets, CSAs, and local food infrastructure where available [3][4][5][11][12][13].
- **Population and equity:** population, income, poverty and deep poverty, race and ethnicity, language, age, disability, vehicle access, transit dependence, and internet access [14][15].
- **Food insecurity and cost:** overall, child, and senior food insecurity estimates; food budget shortfall; average meal cost; SNAP, WIC, and school meal eligibility and participation proxies [6][7][8].
- **Health:** diabetes, obesity, high blood pressure, poor physical health, disability, and health-related social needs [9][10].
- **Production and land:** farm counts and acreage, agricultural sales, community gardens, urban farms, and local land data where available [5].
- **Resilience:** hurricane, flood, heat, and other hazards; social vulnerability; community resilience; supply-chain critical infrastructure [16].

### 4.2 Derived signals

| Signal | Question it answers | Core inputs | Primary users |
|---|---|---|---|
| Food Access Gap Index | Where do distance, income, and vehicle constraints combine to limit retail access? | Retailer locations, tract geometry, vehicle access, income [3][11][14] | Planners, transit, CBOs |
| Food Sovereignty Score | What is the community's composite capacity across access, affordability, health, production, distribution, and resilience? | All six domains | All |
| Nutrition–Health Burden | Where does poor food access co-locate with elevated chronic disease prevalence? | Access gap, PLACES indicators [9][10] | Public health, counties |
| Economic Leakage / Local Capture Opportunity | How much food spending might plausibly be retained through local production, processing, and purchasing? | Retail sales proxies, production capacity, population, income [5] | Economic development |
| Production Opportunity Index | Where are land, climate, workforce, infrastructure, and market conditions suitable for gardens, controlled-environment agriculture, or food enterprises? | Land and farm data, workforce, infrastructure [5] | Economic development, CBOs |
| Food System Resilience Index | How exposed is food access to hazard disruption, retail concentration, and low redundancy? | Hazard exposure, store concentration, social vulnerability [16] | Emergency management |
| Intervention Priority Score | Where should limited capital go first? | Weighted composite of need, feasibility, impact, equity | City, county, state |
| Public ROI Signal | What is the scenario range of benefit from improved access, cost avoidance, local activity, and reduced disruption? | All of the above, plus user-adjustable assumptions | State, economic development |

---

## 5. Scoring Methodology (Prototype)

![Derived signal scoring pipeline](../../assets/diagrams/scoring-pipeline.png)

*Figure 4 — Deterministic scoring pipeline: validation, normalization, orientation, weighting and publication.*

The index is built to be inspectable rather than authoritative. Each input is converted to a 0–100 value by percentile ranking **within the selected comparison geography** (tracts within a county, counties within a state), then oriented so that higher consistently means either greater need or greater capacity depending on the subscore. Every displayed score is accompanied by the raw input values, the source and vintage, and a confidence flag.

**Table 2. Food Sovereignty Score — prototype dimension weights**

| Dimension | Weight | Representative inputs | Orientation | Primary sources |
|---|---|---|---|---|
| Access | 25% | Distance to nearest full-line retailer; SNAP retailer density and mix; vehicle access; transit dependence | Higher = greater access | [3][4][11][14] |
| Affordability and economic need | 20% | Poverty and deep poverty; food budget shortfall; average meal cost; assistance eligibility | Higher = greater need | [6][8][14] |
| Health burden | 20% | Diabetes, obesity, hypertension, poor physical health prevalence | Higher = greater burden | [9][10] |
| Production opportunity | 15% | Farm acreage and sales; garden and urban-farm presence; land availability; market proximity | Higher = greater capacity | [5] |
| Distribution and infrastructure | 10% | Aggregation, processing, storage assets; retail concentration | Higher = greater capacity | [5] |
| Resilience | 10% | Hazard exposure; social vulnerability; community resilience; redundancy | Higher = greater resilience | [16] |

Three properties are non-negotiable in implementation. First, **sensitivity analysis is published**: weights are perturbed across a defined range and any geography whose rank shifts materially is flagged. Second, **the Intervention Priority Score uses separately configured weights** (illustrative defaults: need 40 percent, feasibility 25 percent, impact 20 percent, equity 15 percent) because prioritization is a different question from condition assessment. Third, **the composite never travels alone**: exports include the component subscores and the underlying indicator table.

This is a hackathon starting point, not a validated policy index. The weights above reflect judgment about salience, not empirical calibration. Section 11 sets out the validation work required before the score is used in allocation decisions.

---

## 6. From Indicators to Actionable Planning Signals

The value of the framework lies in the transition from description to decision. The Food Access Gap Index identifies where access constraints concentrate and therefore where mobile markets, transit adjustments, or retailer incentive programs are worth testing. The Nutrition–Health Burden signal lets a county health department co-fund interventions that sit at the intersection of food access and chronic disease. The Production Opportunity Index converts land, workforce, and infrastructure data into candidate sites for community gardens, hydroponic or controlled-environment operations, or cooperatives. The Economic Leakage signal frames local capture as a share of existing food spending that might plausibly be redirected — an economic development hypothesis, not a promise [18][19]. The Resilience Index identifies tracts where a single store closure or a single flooded corridor would remove access entirely.

The Public ROI Signal aggregates these into a scenario with explicit, editable assumptions and a visible range. It exists to support capital allocation discipline — better targeting of grants, incentives, and public land — not to assert that a given intervention will produce a given saving [17].

---

## 7. Snowflake-Centered Architecture

![Snowflake medallion lineage](../../assets/diagrams/snowflake-lineage.png)

*Figure 5 — Snowflake medallion lineage separating raw evidence, canonical observations, feature marts, application views and metadata.*

![Hackathon deployment architecture](../../assets/diagrams/deployment-architecture.png)

*Figure 6 — Cost-conscious deployment architecture with live Snowflake access and cached demo fallback.*

Snowflake serves as the authoritative system of record. Trial accounts provide free evaluation usage, and production cost is consumption-based across storage, compute, and data transfer — a structure compatible with a cost-conscious pilot in a single county or metropolitan area [22][23]. Snowflake's native geospatial functions, Snowpark dataframes, Marketplace data, and Cortex services allow the analytical layer to run where the data lives [24]. The hackathon implementation uses a Python FastAPI evidence service and hosted React + TypeScript frontend; Streamlit in Snowflake remains an optional lightweight operations surface. Cortex Search provides low-latency hybrid vector and keyword retrieval over Snowflake data for retrieval-augmented applications, and Cortex vector embedding functions support semantic indexing of plans, policy documents, and prior grant narratives [25][26]. Gemma inference may run outside Snowflake without compromising the architecture, because the model never holds authoritative state.

```mermaid
flowchart TB
    subgraph SRC["Public data sources"]
        A1["USDA ERS Food Access Research Atlas / SRAM"]
        A2["USDA Food Environment Atlas"]
        A3["Feeding America Map the Meal Gap"]
        A4["CDC PLACES"]
        A5["USDA SNAP Retailer Locator"]
        A6["Census ACS 5-year"]
        A7["FEMA National Risk Index"]
        A8["Local assets: gardens, markets, land"]
    end

    subgraph SF["Snowflake account"]
        B1["RAW: immutable landing, source metadata"]
        B2["STAGED: typed, GEOID-keyed, vintage registry"]
        B3["FEATURES: normalized 0-100 indicators"]
        B4["APP: serving views, composite index + Cortex Search"]
        B5["META: weights, source registry, audit metadata"]
        B6["FastAPI + React/TypeScript: map, layers, detail panels"]
    end

    C1["Evidence Pack Builder: deterministic JSON"]
    C2["Gemma 3 instruction-tuned: 1B / 4B / 12B / 27B"]
    C3["Guardrail validator: numeric whitelist + citation check"]
    C4["Exports: development plan, policy brief, resident summary"]

    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    A5 --> B1
    A6 --> B1
    A7 --> B1
    A8 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B6
    B4 --> C1
    B3 --> C1
    B5 -. weights + lineage .-> B3
    B6 --> C1
    C1 --> C2
    C2 --> C3
    C3 -->|passes| C4
    C3 -->|fails| C2
    C4 --> D1["Residents, CBOs, city and county staff, state agencies"]
```

Two design decisions follow from this diagram. The **RAW schema is immutable**: every ingest writes a new partition with its source URL, retrieval timestamp, and license note, so any downstream score can be reconstructed. And **the evidence pack is generated by deterministic code, not by a model** — the LLM's input is a fixed JSON document produced by SQL, which makes validation tractable.

---

## 8. Gemma's Role and Guardrails

![Evidence-bound Gemma planning loop](../../assets/diagrams/evidence-ai-loop.png)

*Figure 7 — Evidence-bound AI loop: Gemma receives structured evidence, while validation and human review constrain output.*

Gemma 3 open-weight models are available in 1B, 4B, 12B, and 27B parameter sizes with instruction-tuned variants; the 4B, 12B, and 27B models accept text and image inputs, support a 128K context window, and cover more than 140 languages [27][28][29]. Those properties make a small instruction-tuned model practical for structured-output generation and multilingual communication on modest infrastructure. A hackathon implementation can run Gemma 3 4B IT locally or via a hosted endpoint [29].

**What Gemma does.** It converts a structured evidence pack into four narrative forms: a resident-facing practical action plan, a community-organization grant evidence summary, a city or county development plan, and a state-level economic and quality-of-life brief. It performs translation across the languages present in the selected geography, and it formats exported Markdown and PDF documents.

**What Gemma does not do.** It does not compute indicators, retrieve facts not present in the evidence pack, estimate costs, or assert causal relationships. Every number in a generated narrative must appear in the evidence pack.

**Guardrails, in implementation order:**

1. **Deterministic evidence pack.** Structured JSON containing only fields retrieved from Snowflake, each tagged with source, vintage, and units.
2. **Numeric whitelist validation.** A post-generation parser extracts every numeric token from the output and rejects the response if any token is absent from the evidence pack.
3. **Field-level citation requirement.** The prompt requires inline field references; unresolvable references fail validation.
4. **Language constraints.** Prohibited constructions include causal claims linking interventions to health-cost savings, definitive ROI statements, and deficit framing of neighborhoods.
5. **Uncertainty statements.** Low-confidence or stale inputs must be described as such in the narrative.
6. **Human review before public release.** Generated plans are drafts; a responsible official or organization staff member reviews and signs off.
7. **Audit logging.** Prompts, evidence packs, model versions, outputs, and validation results are retained to support reproducibility and public-records requests.
8. **Multilingual parity checks.** Translated outputs are spot-checked against the source-language output by qualified reviewers rather than assumed equivalent.

---

## 9. User Workflows

![Stakeholder user journey](../../assets/diagrams/user-journey.png)

*Figure 8 — Shared evidence-to-action journey across residents, nonprofits, planners and state officials.*

**Residents and community members.** A resident selects a neighborhood and sees food access conditions, cost estimates, existing resources, and resilience exposure, then receives a multilingual practical plan: where to access food, how to enroll in programs, which community assets exist, and how to organize a garden, market, or cooperative — with named contacts drawn from a maintained partner directory.

**Community organizations.** Staff select a service area, identify high-need and high-opportunity tracts, and generate an evidence pack structured to the requirements of common federal applications: need statement, target population, proposed intervention, siting rationale, metrics, and partners [20][21]. This directly addresses the assessment gap USDA AMS identifies [18].

**City and county officials.** Planners compare neighborhoods side by side, test intervention scenarios — mobile market, community garden, hydroponic greenhouse, SNAP incentive, food hub, transit improvement — and export a phased development plan with prioritized locations, stakeholder assignments, performance metrics, and implementation sequencing.

**State and economic development agencies.** Analysts compare counties to identify systemic gaps and investment zones, and connect food sovereignty to quality of life, workforce stability, GDP-supporting local business activity, health-cost containment, and disaster resilience — with scenario assumptions exposed.

---

## 10. Implementation Roadmap

![Implementation roadmap](../../assets/diagrams/implementation-roadmap.png)

*Figure 9 — Implementation roadmap from hackathon vertical slice to validated policy-grade platform.*

| Phase | Scope | Key deliverables | Exit criteria |
|---|---|---|---|
| 0 — Data foundation | Florida subset ingest: ACS, FARA/SRAM, Food Environment Atlas, CDC PLACES, FEMA NRI, SNAP retailers [3][5][9][11][14][16] | RAW/STAGED/FEATURES/APP/META schemas; vintage registry; lineage documentation | Every table reproducible from a documented script |
| 1 — Map and detail | React + TypeScript dashboard served by FastAPI; geography selector; layer toggles; tract and county panels | Live map; original-data table beside normalized scores; confidence flags | A planner can answer "where is need highest?" unaided |
| 2 — Evidence and narrative | Evidence pack builder; Gemma integration; guardrail validator | Four audience narratives with field citations; validator test suite | Numeric whitelist rejects 100% of injected unsupported figures |
| 3 — Planning outputs | Scenario comparison; plan export; policy brief export | Markdown/PDF development plan; one-page proposal | Exported plan passes human review against a rubric |
| 4 — Pilot | One county or metropolitan partnership; local asset data; partner directory | Pilot data agreement; quarterly indicator refresh; usage metrics | Documented decision uptake in at least one planning process |

The hackathon demonstration covers Phases 0 through 3 on Miami-Dade within the two-minute format: open the state map, toggle four layers, select a priority tract, display original indicators beside derived scores, generate the plan, show the city-official and Spanish-language resident outputs, and export a one-page proposal.

---

## 11. Validation and Evaluation Plan

![Validation and evaluation loop](../../assets/diagrams/validation-loop.png)

*Figure 10 — Validation loop combining technical tests, expert review, community feedback and iterative learning.*

**Data validation.** Automated reconciliation of ingested totals against published national and state benchmarks; schema and GEOID integrity tests; coverage audits that report the share of tracts with complete inputs for each indicator; and a mandatory vintage registry so no score is presented without its as-of date.

**Index validation.** Four components. *Face validity*: structured review sessions with planners, public health staff, and community organizations who assess whether high-scoring tracts match local knowledge. *Sensitivity analysis*: systematic weight perturbation with rank-stability reporting. *Convergent validity*: comparison of the Food Sovereignty Score against independent benchmarks — notably Map the Meal Gap county estimates and CDC PLACES health outcomes — with the explicit expectation of partial, not complete, correlation [7][9]. *Dimensionality testing*: principal component and factor analysis to test whether the six proposed dimensions are empirically separable or whether the weight structure should be revised.

**AI evaluation.** A held-out test set of geographies with known answers measures numeric fidelity, citation resolution rate, and prohibited-claim rate. Human raters score usefulness, clarity, tone, and absence of deficit framing on a defined rubric. Red-team prompts attempt to induce unsupported ROI claims, causal health assertions, and invented partner organizations. Multilingual outputs are reviewed by native speakers.

**Outcome evaluation for pilots.** Because causal attribution is the central risk, pilot evaluation is designed as a pre/post comparison with matched comparison geographies rather than a before-and-after claim. Primary process metrics include plan adoption, grant applications submitted and funded, interventions sited, and partner coordination frequency. Secondary indicators include change in retail access measures and program participation. Health and economic outcomes are treated as long-horizon and reported with explicit attribution caveats.

---

## 12. Limitations

*Vintage heterogeneity.* Source data range from annual to multi-year to decennial. A tract's access measure may reflect 2025 retailer records while its demographic context reflects a 2020–2024 ACS five-year estimate [4][14].

*Modeled inputs.* Map the Meal Gap estimates are modeled from state-level relationships, not observed at the county or tract level, and carry estimation error that propagates into any composite [6].

*Modifiable areal unit problem.* Tract boundaries are administrative, not experiential. Aggregation can mask intra-tract variation, particularly in mixed-density neighborhoods.

*Composite index arbitrariness.* The v1 weights are judgment-based. Different defensible weights produce different rankings, which is why sensitivity analysis is mandatory and publishing the components is non-optional.

*Economic uncertainty.* Food relocalization multipliers are context-dependent [19]; leakage and local-capture estimates are indicative, not measured.

*Health attribution.* The expenditure differential associated with food insecurity [17] is associational and does not establish savings from any specific intervention.

*Model risk.* Gemma outputs can be fluent and wrong; guardrails reduce but do not eliminate this. Human review is a control, not a formality [27][28].

*Privacy.* The hackathon uses public aggregate data only. Any future integration of household-level administrative data would require governance not described here.

---

## 13. Governance and Ethics

![Governance and ethics flow](../../assets/diagrams/governance-flow.png)

*Figure 11 — Governance flow from data intake through methodology publication, human review, release and monitoring.*

**Equity framing.** Neighborhoods are described in terms of structural barriers and investable assets, not deficiency. Language is reviewed against a style guide, and community organizations participate in review before public release.

**Transparency.** Weights, formulas, source vintages, and validation results are published. Any user can reconstruct a score from the underlying indicators.

**Accountability.** Generated plans are drafts until a named human approver signs off. Audit logs preserve the full chain from raw data to published narrative for public-records and research purposes.

**Language access.** Multilingual generation is treated as a functional requirement, not a feature, because limited-English-proficiency households are disproportionately affected by access barriers — and translations are verified rather than assumed [14][27].

**Data ethics and licensing.** Only public aggregate sources are used in the prototype; source attribution and license terms are carried in the RAW schema and surfaced in exports. No individual-level or identifiable data is ingested.

**Procurement and durability.** A platform intended for public planning should not create new vendor lock-in. The architecture relies on open-weight models, documented schemas, and exportable data so that a jurisdiction can leave with its analytical assets intact.

**Dual-use caution.** Scores that rank neighborhoods can stigmatize them or be misused in lending, insurance, or policing contexts. NourishOS publishes a use-policy statement prohibiting such application and requires that any downstream redistribution of scores include the component indicators and uncertainty flags.

---

## 14. Conclusion

The United States produces an extraordinary volume of public food-system data and comparatively little public food-system decision support. The result is that the communities with the greatest need are often the least equipped to assemble the evidence required to compete for the capital that could address it.

NourishOS is a deliberate attempt to close that asymmetry. Its contribution is not a new dataset but a reproducible pipeline that turns authoritative sources into transparent derived indicators, a map that functions as an interface to planning, an intervention framework that connects need to feasibility and equity, and an evidence-constrained narrative layer that produces plans a city official can defend and a resident can use.

The economic argument is stated carefully and should remain so. Food sovereignty plausibly supports local business activity, workforce stability, health-cost containment, and disaster continuity; the evidence for these links is real but conditional [17][18][19]. NourishOS therefore publishes scenarios with visible assumptions rather than promised returns.

Most importantly, the composite index presented here is a **prototype**. It is offered with its weights exposed, its uncertainty labeled, and a validation agenda attached, on the premise that a transparent draft is more useful to a community than an opaque product — and that a tool built to support public decisions should be judged by whether the public can interrogate it.

---

## References

1. USDA Economic Research Service. *Food Security in the U.S.: Key Statistics & Graphics.* https://www.ers.usda.gov/topics/food-nutrition-assistance/food-security-in-the-us/key-statistics-graphics
2. USDA Economic Research Service. *Household Food Security in the United States* (report 113622). https://www.ers.usda.gov/publications/113622
3. USDA Economic Research Service. *Food Access Research Atlas — Overview.* https://ers.usda.gov/data-products/food-access-research-atlas
4. USDA Economic Research Service. *Food Access Research Atlas — Download the Data.* https://ers.usda.gov/data-products/food-access-research-atlas/download-the-data
5. USDA Economic Research Service. *Food Environment Atlas — Data Access and Documentation Downloads.* https://ers.usda.gov/data-products/food-environment-atlas/data-access-and-documentation-downloads
6. Feeding America. *Map the Meal Gap — How We Got the Map Data.* https://www.feedingamerica.org/research/map-the-meal-gap/how-we-got-the-map-data
7. Feeding America. *Map the Meal Gap — By County.* https://www.feedingamerica.org/research/map-the-meal-gap/by-county
8. Feeding America. *Map the Meal Gap 2025 Report.* https://feedingamerica.org/sites/default/files/2025-05/Map%20the%20Meal%20Gap%202025%20Report.pdf
9. Centers for Disease Control and Prevention. *PLACES: Data Portal.* https://www.cdc.gov/places/tools/data-portal.html
10. Centers for Disease Control and Prevention. *PLACES Census Tract Data, GIS-Friendly Format (2025).* https://data.cdc.gov/500-Cities-Places/PLACES-Census-Tract-Data-GIS-Friendly-Format-2025-/yjkw-uj5s
11. USDA Food and Nutrition Service. *SNAP Retailer Locator.* https://www.fna.usda.gov/snap/retailer-locator
12. USDA Food and Nutrition Service. *SNAP Retailer Locator — Data.* https://www.fna.usda.gov/snap/retailer-locator/data
13. USDA Food and Nutrition Service. *SNAP Retailer Location Data Feature Service.* https://services.arcgis.com/njFNhDsUCentVYJW/arcgis/rest/services/snap_retailer_location_data/FeatureServer/47
14. U.S. Census Bureau. *American Community Survey — Data via API.* https://www.census.gov/programs-surveys/acs/data/data-via-api.html
15. U.S. Census Bureau. *American Community Survey 5-Year Data.* https://www.census.gov/data/developers/data%2Dsets/acs%2D5year.html
16. FEMA. *National Risk Index Data.* https://www.fema.gov/about/openfema/data-sets/national-risk-index-data
17. Berkowitz SA, Basu S, Meigs JB, Seligman HK. State-Level and County-Level Estimates of Health Care Costs Associated with Food Insecurity. *Preventing Chronic Disease* (2019). https://pmc.ncbi.nlm.nih.gov/articles/PMC6741857/
18. USDA Agricultural Marketing Service. *The Economics of Local Food Systems: A Toolkit to Guide Community Discussions, Assessments, and Choices.* https://www.ams.usda.gov/publications/content/economics-local-food-systems-toolkit-guide-community-discussions-assessments
19. *Sustainability* 12(9):3524 — systematic review of food relocalization multipliers. https://www.mdpi.com/2071-1050/12/9/3524
20. USDA National Institute of Food and Agriculture. *Community Food Projects Competitive Grants Program.* https://www.nifa.usda.gov/grants/funding-opportunities/community-food-projects-competitive-grants-program
21. USDA Agricultural Marketing Service. *Local Food Promotion Program.* https://www.ams.usda.gov/services/grants/lfpp
22. Snowflake. *Trial Account Documentation.* https://docs.snowflake.com/en/user-guide/admin-trial-account
23. Snowflake. *Pricing Options — Calculator FAQs.* https://www.snowflake.com/en/pricing-options/calculator/feedback-faqs/
24. Snowflake. *Using Snowflake Cortex and Streamlit with Geospatial Data.* https://www.snowflake.com/en/developers/guides/using-snowflake-cortex-and-streamlit-with-geospatial-data/
25. Snowflake. *Cortex Search — Overview.* https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/cortex-search-overview
26. Snowflake. *Cortex Vector Embeddings.* https://docs.snowflake.com/en/user-guide/snowflake-cortex/vector-embeddings
27. Hugging Face. *Welcome Gemma 3: Multimodal, Multilingual, and Long Context.* https://huggingface.co/blog/gemma3
28. Google Developers Blog. *Introducing Gemma 3.* https://developers.googleblog.com/introducing-gemma3/
29. Hugging Face. *Gemma 3 Release Collection.* https://huggingface.co/collections/google/gemma-3-release
