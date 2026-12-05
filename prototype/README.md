# NourishOS Prototype — React + FastAPI (primary) / Streamlit (reference)

Two frontends share one deterministic pipeline. The **primary demo surface is the
React + TypeScript app served by the FastAPI backend**. The Streamlit app under
`app/main.py` is kept as a reference/fallback implementation of the same
evidence contract.

## 1. Data pipeline (run once)

Requires Python 3.12 (`py` launcher or the full path used in CI:
`%LOCALAPPDATA%\Programs\Python\Python312\python.exe`).

```bat
python -m pip install -r requirements.txt
python scripts\ingest_public_data.py --county 12086 --state 12
python scripts\score_indicators.py --county 12086
```

This downloads **real public data** (CDC PLACES 2025, USDA SRAM 2025, FEMA NRI
tract service, TIGER 2023 geometry) into `data/` and writes:

- `data/sample/florida_miami_dade_extract.csv` — 706 Miami-Dade tracts
- `data/sample/tract_geometry.geojson` — tract polygons
- `data/processed/tract_scores.csv` — normalized + scored extract
  (methodology `prototype.v0.1`, weights from `config/indicator_weights.yaml`)

Known gap: Census ACS now requires an API key; median income / poverty /
vehicle-access fields are left **null (shown as N/A, never zero)** unless
`CENSUS_API_KEY` is set and the ingest is re-run.

## 2. Backend (FastAPI)

```bat
python -m pip install -r backend\requirements.txt
python -m uvicorn backend.main:app --port 8000
```

Endpoints: `/api/health`, `/api/summary`, `/api/geojson`, `/api/geographies`,
`/api/geography/{geoid}` (evidence pack), `POST /api/plan`.
Mode labeling is contractual: `DEMO_MODE=true` (default) serves the bundled
extract and the UI labels it **"DEMO · bundled extract (not a live Snowflake
session)"**. Live Snowflake requires credentials in `.env` and `DEMO_MODE=false`.

**Single-process hosting:** after `npm run build`, FastAPI also serves the built
UI from `frontend/dist` — open <http://127.0.0.1:8000/> and one process serves
the app and the API on the same origin. This is the demo/deploy configuration.

## 3. Frontend (React + TypeScript, Vite)

```bat
cd frontend
npm install
npm run dev      # http://localhost:5173, proxies /api -> :8000
npm run build    # strict TypeScript; static output in frontend/dist (host-ready)
```

The UI is a dark command-center layout: MapLibre choropleth of the seven derived
layers, layer toggles with descriptions, county snapshot, jump-to-tract, an
evidence panel (original indicators beside derived scores, source/vintage,
confidence, completeness, caveats, missing-data as N/A) and a stakeholder plan
workflow (community org / city-county / resident / state econ-dev, EN/ES).
Plans are labeled `template_fallback` unless a Gemma provider is configured;
they are never presented as Gemma output when the deterministic renderer runs.
Two optional Gemma paths exist:

- Hosted: `GEMMA_PROVIDER=huggingface` + `HF_TOKEN`, defaulting to
  `google/gemma-3-4b-it` through the OpenAI-compatible Hugging Face router.
- Local: `GEMMA_PROVIDER=local` + `HF_TOKEN`, defaulting to
  `google/gemma-3-1b-it`. Install optional dependencies with
  `python -m pip install -r backend/requirements-gemma-local.txt` after accepting
  the model license on Hugging Face.

## 4. Tests

```bat
python -m pytest tests -q
```

22 tests cover scoring, evidence-pack honesty (N/A policy, provenance), planner
labeling, and the backend API contract (demo-mode labels, GEOID string
preservation, flattened GeoJSON properties, plan provenance).

## 5. Streamlit reference app (fallback)

```bat
python -m pip install -r requirements.txt
python -m streamlit run app/main.py
```
