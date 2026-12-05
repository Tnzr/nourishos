# MLH Codefest December 2026 — NourishOS Submission Fields

## Project name

NourishOS — Food Sovereignty Intelligence Platform

## Source code

https://github.com/Tnzr/nourishos

## Description

```markdown
**NourishOS turns fragmented food-system data into evidence-bound community and economic-development decisions.**

Every community already has food data, but residents, nonprofits, city officials and economic-development leaders rarely share one trusted decision surface. NourishOS combines public USDA, Census, CDC and FEMA evidence into a Miami-Dade food-sovereignty intelligence prototype that can be mapped, reviewed and converted into action.

The React + FastAPI prototype visualizes 706 real Miami-Dade census tracts across transparent derived indicators: food-access gap, affordability need, nutrition-health burden, production opportunity, resilience risk, food sovereignty and intervention priority. Selecting a tract reveals original indicators beside normalized scores, source vintages, confidence and missing-data flags.

NourishOS then ranks economic-development leads where unmet need meets local production opportunity. For each lead it generates a reviewable investment thesis, compares intervention cost scenarios, qualifies seeded government/NGO/community targets, and prepares outreach email copy, a petition draft and a personalized QR-coded flyer. It does **not** autonomously contact officials or submit petitions: human review remains the control point.

The architecture is Snowflake-ready, using a medallion design for raw, staged, feature, application and metadata layers. The hackathon demo runs from a frozen real-data extract produced by the same pipeline when live Snowflake credentials are unavailable. AI-generated narratives are evidence-bound and labeled by provenance; the current demo uses a deterministic fallback unless a working model endpoint is configured.

**Impact:** residents can organize around evidence, NGOs can build grant-ready proposals, planners can compare interventions, and state/economic-development leaders can identify investments that improve quality of life while strengthening local food capacity.

Built with: React, TypeScript, FastAPI, Python, MapLibre GL, Snowflake architecture, Hugging Face/Gemma-compatible evidence-pack design, ElevenLabs narration, USDA Food Access Research Atlas, Census/ACS, CDC PLACES and FEMA National Risk Index.
```

## Technologies Used

React, TypeScript, Python, FastAPI, MapLibre GL, Snowflake, ElevenLabs, Hugging Face, Gemma-compatible inference, USDA, Census ACS, CDC PLACES, FEMA National Risk Index

## AI your project calls

Select only truthfully:

- **ElevenLabs** — used to generate the narrated demo voiceover.
- **Gemma / Hugging Face** — optional runtime path when valid hosted inference credentials are configured; not active in the frozen demo fallback.
- **Do not select Gemini** unless Gemini is actually wired into the running product; the Gemini key was not relabeled as Gemma.

## Live demo link

Optional. Recommended fallback if no hosted deployment is ready:

https://github.com/Tnzr/nourishos#readme

## Other links

- Demo video: `https://github.com/Tnzr/nourishos/blob/main/demo-video/NourishOS-UX-Walkthrough-Final.mp4` after PR merge
- Pitch deck: `https://github.com/Tnzr/nourishos/blob/main/presentation/NourishOS-Pitch-Deck.pptx`
- White paper: `https://github.com/Tnzr/nourishos/blob/main/docs/whitepaper/nourishos-whitepaper.md`
- Implementation PR: https://github.com/Tnzr/nourishos/pull/3

## Prize categories

Recommended:

- **Best Use of Snowflake** — architecture and loader are implemented, but the demo truthfully labels frozen-extract mode because the supplied PAT was blocked by Snowflake network policy.
- Any Social Good / Social Innovation category if offered.
- Any AI/ML category only if the submission permits deterministic evidence-bound fallback plus optional model integration.

Do **not** select “Hand-coded, no AI”.

## AI coding tools

- Devin
- OpenMel / multi-agent coding workflow if listed
- Models used by coding tools: Devin session model; OpenMel reported `glm-5.3` execution and `gpt-6.1-sol` planning. Select the nearest matching entries if required, otherwise use “Not sure which model”.

## Required pre-submit note

Before submitting, merge https://github.com/Tnzr/nourishos/pull/3 or judges opening the repository default branch will not see the implemented React/FastAPI prototype, final video or outreach workflow.
