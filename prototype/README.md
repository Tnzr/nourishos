# NourishOS Prototype Setup Guide

## Current verified status

The hackathon MVP is a **React + TypeScript frontend** with a **Python FastAPI backend** running in truthful demo mode against a frozen real Miami-Dade public-data extract. Streamlit remains in `app/main.py` as a fallback/reference implementation, not the primary demo surface.

Verified locally on 2026-12-05:

- 706 Miami-Dade census tracts load in demo mode.
- `python3 -m pytest tests -q`: **15 passed**.
- `cd frontend && npm run build`: **passes**.
- FastAPI serves the built React app and API on port 8000.
- UI walkthrough verified: map renders, layer toggles work, tract evidence panel opens, deterministic `template_fallback` plan generation works.
- Live Snowflake and Gemma are **not** configured; the UI labels this honestly.

## Prerequisites

| Tool | Version | Check with |
|------|---------|-----------|
| Python | 3.11+ | `python --version` |
| Node.js | 20+ | `node --version` |
| npm | 10+ | `npm --version` |
| Git | any | `git --version` |
| Snowflake account | optional for live mode | — |
| Hugging Face token | optional for Gemma | — |

## 1. Clone and install

```bash
git clone https://github.com/Tnzr/nourishos.git
cd nourishos

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd frontend
npm install
cd ..
```

## 2. Configure environment variables

```bash
cp .env.example .env
```

For the verified hackathon demo path:

```bash
DEMO_MODE=true
GEMMA_PROVIDER=disabled
```

For future live Snowflake mode, fill the Snowflake variables in `.env`. For future Gemma generation, configure `GEMMA_PROVIDER`, `GEMMA_MODEL` and the provider credential. Never commit `.env`.

## 3. Rebuild the data extract (optional)

The repository includes the verified frozen extract. To regenerate it from public sources:

```bash
python scripts/ingest_public_data.py --county 12086 --state 12
python scripts/score_indicators.py --county 12086
```

Current known data gap: Census API access requires a key in this environment, so income/poverty/vehicle/internet inputs remain missing and are displayed as `N/A` rather than zero. Set `CENSUS_API_KEY` when available.

## 4. Build the frontend

```bash
cd frontend
npm run build
cd ..
```

The build emits the React application and the required MapLibre worker into `frontend/dist/`.

## 5. Run the primary React + FastAPI demo

```bash
python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Open:

```text
http://localhost:8000/
```

Useful API endpoints:

- `GET /api/health`
- `GET /api/summary`
- `GET /api/geojson`
- `GET /api/geographies`
- `GET /api/geography/{geoid}`
- `POST /api/plan`

## 6. Run the Streamlit fallback (optional)

```bash
streamlit run app/main.py
```

Use this only as a fallback/reference implementation. The primary demo is the React application.

## 7. 60-second test path

1. Open `http://localhost:8000/`.
2. Confirm the header says demo mode, not live Snowflake.
3. Toggle Food Access Gap, Nutrition-Health Burden and Food Sovereignty Score.
4. Click a tract or select a highest-priority tract.
5. Confirm original indicators, normalized scores, completeness, missing-data warning and caveats appear.
6. Generate a city/county planner plan.
7. Confirm the plan is labeled deterministic `template_fallback`, not Gemma output.

## Validation commands

```bash
python3 -m pytest tests -q
cd frontend && npm run build
python3 - <<'PY'
from backend.main import app, ROWS
print('rows', len(ROWS), 'routes', len(app.routes))
PY
```

## Demo limitations to state honestly

- Demo mode uses a frozen real public-data extract, not a live Snowflake session.
- Gemma is not configured; generated plans are deterministic template output.
- Several Census economic/transport inputs are missing because the Census API required a key during ingestion.
- Production opportunity is a prototype proxy until land-use, zoning and site-suitability inputs are added.
- Scores are percentile prototypes for hackathon decision support, not validated policy indices.
