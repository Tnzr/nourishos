# Kaggle Build with Gemma Submission — NourishOS

## Session

Session B (virtual)

> Change to `Session A (in person)` only if that is the correct registered track.

## Project name + one-line summary

**NourishOS — Food Sovereignty Intelligence Platform**

A need-based strategic economic-development network that turns public food-system data into tract-level intelligence, qualified development leads, reviewable outreach packets and community action artifacts.

## What problem it solves and who it's for

Food insecurity is shaped by access, affordability, transportation, health, climate risk and local production capacity, but that evidence is fragmented across USDA, Census, CDC and FEMA datasets. Public officials, nonprofits and community organizations are often forced to make high-stakes food-system decisions from disconnected spreadsheets.

NourishOS helps residents, community organizations, NGOs, city/county planners and state economic-development officials move from fragmented evidence to coordinated action. The Miami-Dade prototype maps 706 real census tracts, exposes original indicators beside transparent derived signals, ranks where unmet need meets production opportunity, and generates reviewable investment theses, outreach drafts, petitions and personalized QR-coded flyers.

The platform is designed for public agencies, food councils, nonprofits, community organizers and economic-development institutions that need evidence-bound, human-reviewable prioritization rather than another opaque dashboard.

## How Gemma is used

NourishOS uses **Gemma as an evidence-bound narrative layer, not as a source of facts**.

The backend constructs deterministic evidence-pack JSON containing geography, original public indicators, derived scores, methodology metadata, source vintages, caveats and missing-data flags. Gemma receives that structured evidence pack with a constrained system prompt and writes stakeholder-specific development plans for residents, community organizations, city/county planners and state economic-development officials. Gemma is not asked to invent, retrieve or calculate independent numeric evidence.

Implemented integration paths:

- **Primary submitted model target:** `google/gemma-3-4b-it` through Hugging Face Inference Providers / OpenAI-compatible endpoint.
- **Local reproducible path:** `google/gemma-3-1b-it` through local Transformers inference with `GEMMA_PROVIDER=local`.
- **Fallback:** deterministic evidence-bound renderer explicitly labeled `template_fallback` when no working Gemma endpoint is configured.

Important provenance note: the frozen hackathon demo does not relabel Gemini or template output as Gemma. During final submission preparation, hosted Hugging Face inference for `gemma-3-4b-it` returned a payment/quota error, so the deployed demo truthfully falls back to `template_fallback` unless valid local or hosted Gemma credentials are configured.

Relevant implementation files:

- `app/services/ai_planner.py`
- `prompts/development_plan_system.txt`
- `backend/main.py`
- `docs/specs/gemma-guardrails.md`

## Code link

https://github.com/Tnzr/nourishos

## Devpost link

PASTE_PUBLIC_DEVPOST_PROJECT_URL_HERE

## Demo video

PASTE_YOUTUBE_URL_HERE

Corrected local master: https://github.com/Tnzr/nourishos/blob/main/demo-video/NourishOS-UX-Walkthrough-Final.mp4

## Team

PASTE_NAMES_AND_KAGGLE_USERNAMES_HERE
