# NourishOS Prototype Setup Guide

> Status note: implementation is being executed from the specifications in `docs/specs/` and `roadmap/hackathon-plan.yaml`. This guide defines the intended run path and must be updated by the implementation agent once commands are verified.

## Prerequisites

| Tool | Version | Check with | Install |
|------|---------|-----------|---------|
| Python | 3.11+ | `python --version` | https://python.org |
| Git | any | `git --version` | https://git-scm.com |
| Snowflake account | trial or paid | — | https://www.snowflake.com |
| Hugging Face token | optional for Gemma | — | https://huggingface.co |

## 1. Clone the repository

```bash
git clone https://github.com/Tnzr/nourishos.git
cd nourishos
```

## 2. Install dependencies

Target dependency install once the app scaffold lands:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Minimum expected packages:

```text
streamlit
pandas
pydeck
pyyaml
snowflake-connector-python
snowflake-snowpark-python
python-dotenv
requests
```

## 3. Configure environment variables

```bash
cp .env.example .env
```

For hackathon demo mode, the minimum configuration is:

```bash
DEMO_MODE=true
GEMMA_PROVIDER=disabled
```

For live Snowflake mode, fill:

```bash
SNOWFLAKE_ACCOUNT=
SNOWFLAKE_USER=
SNOWFLAKE_PASSWORD=
SNOWFLAKE_ROLE=
SNOWFLAKE_WAREHOUSE=
SNOWFLAKE_DATABASE=NOURISHOS
SNOWFLAKE_SCHEMA=APP
```

For Gemma generation, configure one provider path:

```bash
GEMMA_PROVIDER=huggingface
GEMMA_MODEL=google/gemma-3-4b-it
HF_TOKEN=
# or
GEMMA_PROVIDER=endpoint
GEMMA_ENDPOINT_URL=
```

Never commit `.env` or real credentials.

## 4. Initialize Snowflake

With a permitted Snowflake role, run in order:

```sql
-- sql/001_create_schemas.sql
-- sql/002_create_tables.sql
-- sql/003_feature_marts.sql
```

The table DDL is idempotent. Rerunning setup must not erase loaded data.

## 5. Load and score data

Target commands once implementation lands:

```bash
python scripts/ingest_public_data.py --geography florida --county 12086
python scripts/score_indicators.py --geography florida --county 12086
```

Data coverage must be real or explicitly labeled as a limited extract. Do not fabricate numeric data.

## 6. Run the prototype

Target command:

```bash
streamlit run app/main.py
```

Then open the local URL shown by Streamlit.

## 7. 30-second test path

1. Open the map.
2. Select Florida/Miami-Dade.
3. Toggle Food Access Gap, Nutrition-Health Burden, Production Opportunity and Resilience layers.
4. Select a geography.
5. Confirm original indicators, derived scores, source vintages and missing-data flags appear.
6. Generate a city/county planner plan.
7. Generate a community organization plan.
8. Export or copy the resulting plan.

## Fallback demo mode

If Snowflake or Gemma credentials are unavailable, run with:

```bash
DEMO_MODE=true
```

Demo mode must use cached extracts exported from the same schema or clearly documented sample fixtures. It must not pretend to be a live Snowflake session. Capture screenshots or video before presentation as demo insurance.

## Troubleshooting

- **Missing Snowflake credentials** → use `DEMO_MODE=true` and document the limitation.
- **Gemma unavailable** → use deterministic evidence rendering and do not describe it as Gemma-generated.
- **GEOID joins fail** → verify GEOIDs are strings, not integers; preserve leading zeroes.
- **Map does not load** → confirm geometry files/extracts exist and the selected geography has data.
- **Missing data appears as zero** → fix ingestion/scoring; missing values must remain null or `N/A`.

## Implementation notes

Authoritative implementation requirements live in:

- `docs/specs/README.md`
- `docs/specs/data-contract.md`
- `roadmap/hackathon-plan.yaml`
- `AGENTS.md`
