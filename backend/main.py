"""NourishOS FastAPI backend for the React hackathon demo.

Serves the frozen, real public-data extract in DEMO mode. The API is explicit
that this is not a live Snowflake session unless Snowflake credentials and
integration are configured.
"""
from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SCORES_CSV = DATA / "processed" / "tract_scores.csv"
GEOMETRY_JSON = DATA / "sample" / "tract_geometry.geojson"
REGISTRY_JSON = DATA / "sample" / "source_registry.json"
FRONTEND_DIST = ROOT / "frontend" / "dist"
METHODOLOGY_VERSION = "prototype.v0.1"

LAYERS = [
    {
        "id": "score_food_access_gap_score",
        "label": "Food Access Gap",
        "kind": "need",
        "description": "Higher means worse access / greater access need",
        "color": "#ff6b6b",
    },
    {
        "id": "score_affordability_need_score",
        "label": "Affordability Need",
        "kind": "need",
        "description": "Higher means greater economic need",
        "color": "#ffb86b",
    },
    {
        "id": "score_nutrition_health_burden_score",
        "label": "Nutrition-Health Burden",
        "kind": "need",
        "description": "Higher means greater diet-sensitive health burden",
        "color": "#f15bb5",
    },
    {
        "id": "score_production_opportunity_score",
        "label": "Production Opportunity",
        "kind": "capacity",
        "description": "Higher means stronger local production opportunity",
        "color": "#2ec4b6",
    },
    {
        "id": "score_resilience_risk_score",
        "label": "Resilience Risk",
        "kind": "need",
        "description": "Higher means greater hazard / resilience risk",
        "color": "#9b5de5",
    },
    {
        "id": "score_food_sovereignty_score",
        "label": "Food Sovereignty Score",
        "kind": "capacity",
        "description": "Higher means stronger prototype composite capacity",
        "color": "#43aa8b",
    },
    {
        "id": "score_intervention_priority_score",
        "label": "Intervention Priority",
        "kind": "need",
        "description": "Higher means higher prototype intervention priority",
        "color": "#f9c74f",
    },
]

RAW_INDICATORS = [
    ("population", "Population", "count", "cdc_places_2025"),
    ("total_population_18plus", "Adult population", "count", "cdc_places_2025"),
    ("diabetes_rate", "Diabetes prevalence", "percent", "cdc_places_2025"),
    ("obesity_rate", "Obesity prevalence", "percent", "cdc_places_2025"),
    ("high_blood_pressure_rate", "High blood pressure", "percent", "cdc_places_2025"),
    ("poor_physical_health_rate", "Poor physical health", "percent", "cdc_places_2025"),
    ("disability_rate", "Disability prevalence", "percent", "cdc_places_2025"),
    ("food_insecurity_social_need_rate", "Food insecurity social-need measure", "percent", "cdc_places_2025"),
    ("snap_participation_rate", "SNAP participation social-need measure", "percent", "cdc_places_2025"),
    ("low_income_low_access_flag", "Low-income / low-access flag", "0/1", "usda_sram_2025"),
    ("low_access_population", "Population in low-access area", "count", "usda_sram_2025"),
    ("low_income_low_access_share", "Low-income low-access share", "ratio", "usda_sram_2025"),
    ("nri_risk_score", "FEMA NRI risk score", "score", "fema_nri_tracts"),
    ("nri_social_vulnerability_score", "FEMA social vulnerability", "score", "fema_nri_tracts"),
    ("nri_community_resilience_score", "FEMA community resilience", "score", "fema_nri_tracts"),
    ("median_income", "Median household income", "dollars", "census_acs_2023"),
    ("poverty_rate", "Poverty rate", "percent", "census_acs_2023"),
    ("no_vehicle_rate", "Households without vehicle", "percent", "census_acs_2023"),
    ("no_internet_rate", "Households without internet", "percent", "census_acs_2023"),
]

DERIVED_KEYS = [layer["id"] for layer in LAYERS]


def number(value: Any) -> float | None:
    try:
        if value in (None, ""):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def fmt(value: Any, digits: int = 1) -> str:
    v = number(value)
    if v is None:
        return "N/A"
    if abs(v) >= 1000:
        return f"{v:,.0f}"
    return f"{v:.{digits}f}".rstrip("0").rstrip(".")


def load_rows() -> list[dict[str, Any]]:
    if not SCORES_CSV.exists():
        raise RuntimeError("data/processed/tract_scores.csv is missing")
    rows: list[dict[str, Any]] = []
    with SCORES_CSV.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            item: dict[str, Any] = dict(row)
            item["geography_id"] = str(row["geography_id"])
            tract_code = item["geography_id"][-6:]
            item["name"] = row.get("name") or f"Miami-Dade Census Tract {tract_code}"
            for key in set(row.keys()):
                if key.endswith("_score") or key.startswith("norm_") or key in {x[0] for x in RAW_INDICATORS}:
                    item[key] = number(row.get(key))
            rows.append(item)
    return rows


def load_geometry() -> dict[str, Any]:
    if not GEOMETRY_JSON.exists():
        return {"type": "FeatureCollection", "features": []}
    return json.loads(GEOMETRY_JSON.read_text(encoding="utf-8"))


def load_registry() -> list[dict[str, Any]]:
    if not REGISTRY_JSON.exists():
        return []
    return json.loads(REGISTRY_JSON.read_text(encoding="utf-8"))


ROWS = load_rows()
GEOMETRY = load_geometry()
REGISTRY = load_registry()
ROW_BY_ID = {row["geography_id"]: row for row in ROWS}

app = FastAPI(title="NourishOS API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PlanRequest(BaseModel):
    geography_id: str
    stakeholder: str = "community_org"
    language: str = "en"
    focus: str = "all"


def score_summary(row: dict[str, Any]) -> dict[str, Any]:
    return {
        layer["id"].replace("score_", "").replace("_score", ""): {
            "value": row.get(layer["id"]),
            "label": layer["label"],
            "interpretation": layer["description"],
            "kind": layer["kind"],
        }
        for layer in LAYERS
    }


def evidence_pack(row: dict[str, Any]) -> dict[str, Any]:
    indicators = []
    missing = []
    for key, label, unit, source_id in RAW_INDICATORS:
        value = row.get(key)
        norm = row.get(f"norm_{key}")
        if value is None:
            missing.append({"id": key, "label": label, "status": "not available for this geography"})
        indicators.append(
            {
                "id": key,
                "label": label,
                "raw_value": value if value is not None else "N/A",
                "unit": unit,
                "normalized_value": norm if norm is not None else "N/A",
                "source_id": source_id,
                "confidence": "medium" if source_id == "cdc_places_2025" else "high",
                "year": "2024" if source_id == "fema_nri_tracts" else ("2025" if source_id in {"cdc_places_2025", "usda_sram_2025"} else "2019-2023"),
            }
        )
    caveats = [
        "Composite scores use prototype percentile methodology and are not validated for policy use.",
        "CDC PLACES measures are model-based small-area estimates, not census measurements.",
        "FEMA NRI values are tract-level inputs from the 2024 National Risk Index release.",
    ]
    census_inputs = ["median_income", "poverty_rate", "no_vehicle_rate", "no_internet_rate"]
    if any(row.get(key) is None for key in census_inputs):
        caveats.append("Some Census economic/transport inputs are missing in this demo extract and remain N/A rather than zero.")
    return {
        "schema_version": "nourishos.evidence.v1",
        "geography": {
            "id": row["geography_id"],
            "level": "tract",
            "name": row["name"],
            "state": "FL",
            "county": "Miami-Dade",
        },
        "methodology": {
            "version": row.get("score_methodology_version") or METHODOLOGY_VERSION,
            "normalized_scale": "0-100 percentile within Miami-Dade tracts",
            "disclaimer": "Prototype composite methodology; not yet validated for policy use.",
        },
        "indicators": indicators,
        "derived_scores": score_summary(row),
        "sources": REGISTRY,
        "missing_data": missing,
        "caveats": caveats,
        "data_completeness_score": row.get("data_completeness_score"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"ok": True, "rows": len(ROWS), "mode": "demo"}


@app.get("/api/summary")
def summary() -> dict[str, Any]:
    populated = {layer["id"]: sum(1 for row in ROWS if row.get(layer["id"]) is not None) for layer in LAYERS}
    top = sorted(
        (row for row in ROWS if row.get("score_intervention_priority_score") is not None),
        key=lambda row: row["score_intervention_priority_score"],
        reverse=True,
    )[:5]
    return {
        "product": "NourishOS",
        "subtitle": "Food Sovereignty Intelligence Platform",
        "mode": "demo",
        "mode_label": "DEMO MODE — frozen real public-data extract, not live Snowflake",
        "methodology_version": METHODOLOGY_VERSION,
        "geography": {"state": "Florida", "county": "Miami-Dade", "tract_count": len(ROWS)},
        "layers": LAYERS,
        "layer_populated_counts": populated,
        "sources": REGISTRY,
        "top_priority": [
            {
                "geography_id": row["geography_id"],
                "name": row["name"],
                "score": row.get("score_intervention_priority_score"),
            }
            for row in top
        ],
    }


@app.get("/api/geojson")
def geojson() -> dict[str, Any]:
    features = []
    for feature in GEOMETRY.get("features", []):
        geoid = str(feature.get("properties", {}).get("geography_id"))
        row = ROW_BY_ID.get(geoid)
        if not row:
            continue
        props: dict[str, Any] = {
            "geography_id": geoid,
            "name": row["name"],
            "population": row.get("population"),
            "data_completeness_score": row.get("data_completeness_score"),
        }
        for key in DERIVED_KEYS:
            value = row.get(key)
            if value is not None:
                props[key] = value
        features.append({"type": "Feature", "properties": props, "geometry": feature["geometry"]})
    return {"type": "FeatureCollection", "features": features}


@app.get("/api/geographies")
def geographies() -> list[dict[str, Any]]:
    return [
        {
            "geography_id": row["geography_id"],
            "name": row["name"],
            "population": row.get("population"),
            "intervention_priority": row.get("score_intervention_priority_score"),
            "food_sovereignty": row.get("score_food_sovereignty_score"),
            "data_completeness": row.get("data_completeness_score"),
        }
        for row in sorted(ROWS, key=lambda item: item.get("score_intervention_priority_score") or -1, reverse=True)
    ]


@app.get("/api/geography/{geoid}")
def geography(geoid: str) -> dict[str, Any]:
    row = ROW_BY_ID.get(str(geoid))
    if not row:
        raise HTTPException(status_code=404, detail="Geography not found")
    return evidence_pack(row)


def source_value(row: dict[str, Any], key: str) -> str:
    return fmt(row.get(key))


def render_plan(row: dict[str, Any], req: PlanRequest) -> str:
    names = {
        "community_org": ("community organization / food council", "organización comunitaria / consejo alimentario"),
        "city_county": ("city/county planner", "planificador municipal/condal"),
        "resident": ("resident / community member", "residente / miembro de la comunidad"),
        "state": ("state / economic-development official", "funcionario estatal / de desarrollo económico"),
    }
    audience_en, audience_es = names.get(req.stakeholder, (req.stakeholder, req.stakeholder))
    es = req.language == "es"
    audience = audience_es if es else audience_en
    title = "Plan de Desarrollo de Soberanía Alimentaria" if es else "Food Sovereignty Development Plan"

    role_actions = {
        "resident": {
            "en": [
                "Use the evidence panel as a starting point, then use local food-council contacts and public 211/SNAP-retailer directories to identify nearby food resources.",
                "Join or organize a neighborhood walking audit to validate access barriers, transit needs, safety concerns and culturally appropriate food priorities.",
                "Bring the evidence panel to a tenant association, neighborhood association or food council meeting and request one small pilot action.",
            ],
            "es": [
                "Use el panel de evidencia como punto de partida y luego consulte contactos del consejo alimentario local y directorios públicos 211/minoristas SNAP para identificar recursos alimentarios cercanos.",
                "Participe u organice una auditoría comunitaria a pie para validar barreras de acceso, necesidades de transporte, seguridad y prioridades alimentarias culturalmente apropiadas.",
                "Lleve el panel de evidencia a una asociación de vecinos o consejo alimentario y solicite una acción piloto pequeña.",
            ],
        },
        "community_org": {
            "en": [
                "Convene residents, mutual-aid groups, health partners and food retailers to validate the tract evidence before selecting a pilot site.",
                "Package the evidence panel into a grant narrative with baseline metrics, target population, missing-data caveats and community-validation notes.",
                "Pilot one access intervention—mobile market, community fridge, garden network, buying club or retailer partnership—and publish monthly participation and affordability metrics.",
            ],
            "es": [
                "Convoque a residentes, grupos de ayuda mutua, socios de salud y minoristas de alimentos para validar la evidencia del tracto antes de seleccionar un sitio piloto.",
                "Convierta el panel de evidencia en una narrativa de subvención con métricas iniciales, población objetivo, advertencias de datos faltantes y notas de validación comunitaria.",
                "Pilote una intervención de acceso —mercado móvil, nevera comunitaria, red de huertos, club de compra o alianza con minoristas— y publique métricas mensuales de participación y asequibilidad.",
            ],
        },
        "city_county": {
            "en": [
                "Assign planning, public-health, transit and economic-development staff to verify land use, permitting, transportation and operational constraints.",
                "Prioritize one implementation package with site options, owner, permit path, operating partner, budget range and quarterly performance indicators.",
                "Use the evidence pack in commission briefing materials while labeling prototype scores and missing Census inputs transparently.",
            ],
            "es": [
                "Asigne personal de planificación, salud pública, tránsito y desarrollo económico para verificar uso de suelo, permisos, transporte y restricciones operativas.",
                "Priorice un paquete de implementación con opciones de sitio, responsable, ruta de permisos, socio operativo, rango de presupuesto e indicadores trimestrales.",
                "Use el paquete de evidencia en materiales de presentación municipal, etiquetando transparentemente los puntajes prototipo y los datos Census faltantes.",
            ],
        },
        "state": {
            "en": [
                "Compare this tract with county and state investment zones to determine whether the appropriate instrument is planning capacity, capital funding, technical assistance or infrastructure support.",
                "Align potential funding with workforce, health-cost containment, resilience and local-food economic-development outcomes without treating associational health-cost figures as causal savings.",
                "Require grantees to report baseline, participation, affordability, local procurement and resilience metrics so state investment can be evaluated comparatively.",
            ],
            "es": [
                "Compare este tracto con zonas de inversión del condado y del estado para determinar si el instrumento apropiado es capacidad de planificación, capital, asistencia técnica o apoyo de infraestructura.",
                "Alinee la financiación potencial con resultados de empleo, contención de costos de salud, resiliencia y desarrollo económico alimentario local sin tratar cifras asociativas de costos de salud como ahorros causales.",
                "Exija que los beneficiarios reporten métricas iniciales, participación, asequibilidad, compras locales y resiliencia para evaluar comparativamente la inversión estatal.",
            ],
        },
    }
    actions = role_actions.get(req.stakeholder, role_actions["community_org"])["es" if es else "en"]

    if es:
        lines = [
            f"# {title} — {row['name']}",
            "",
            f"*Audiencia: {audience} · Proveedor: template_fallback · Metodología: {METHODOLOGY_VERSION} · Salida determinística basada en evidencia; no es salida de Gemma.*",
            "",
            "## Resumen de evidencia",
            f"- Población: {source_value(row, 'population')}",
            f"- Prevalencia de diabetes: {source_value(row, 'diabetes_rate')}%",
            f"- Prevalencia de obesidad: {source_value(row, 'obesity_rate')}%",
            f"- Prevalencia de hipertensión: {source_value(row, 'high_blood_pressure_rate')}%",
            f"- Puntaje de brecha de acceso alimentario: {source_value(row, 'score_food_access_gap_score')}/100",
            f"- Puntaje de carga nutricional-sanitaria: {source_value(row, 'score_nutrition_health_burden_score')}/100",
            f"- Puntaje prototipo de soberanía alimentaria: {source_value(row, 'score_food_sovereignty_score')}/100",
            f"- Completitud de datos: {source_value(row, 'data_completeness_score')}%",
            "",
            "## Interpretación prioritaria",
            "- Los puntajes son percentiles dentro de los tractos de Miami-Dade; son señales comparativas de planificación, no metas políticas validadas.",
            "- Los datos faltantes se muestran como N/A y nunca se tratan como cero.",
        ]
    else:
        lines = [
            f"# {title} — {row['name']}",
            "",
            f"*Audience: {audience} · Provider: template_fallback · Methodology: {METHODOLOGY_VERSION} · Deterministic evidence-bound output, not Gemma output.*",
            "",
            "## Evidence snapshot",
            f"- Population: {source_value(row, 'population')}",
            f"- Diabetes prevalence: {source_value(row, 'diabetes_rate')}%",
            f"- Obesity prevalence: {source_value(row, 'obesity_rate')}%",
            f"- High blood pressure prevalence: {source_value(row, 'high_blood_pressure_rate')}%",
            f"- Food Access Gap score: {source_value(row, 'score_food_access_gap_score')}/100",
            f"- Nutrition-Health Burden score: {source_value(row, 'score_nutrition_health_burden_score')}/100",
            f"- Food Sovereignty prototype score: {source_value(row, 'score_food_sovereignty_score')}/100",
            f"- Data completeness: {source_value(row, 'data_completeness_score')}%",
            "",
            "## Priority interpretation",
            "- Scores are percentiles within Miami-Dade tracts; they are comparative planning signals, not validated policy targets.",
            "- Missing inputs are shown as N/A and are never treated as zero.",
        ]

    burden = number(row.get("score_nutrition_health_burden_score"))
    access = number(row.get("score_food_access_gap_score"))
    production = number(row.get("score_production_opportunity_score"))
    if burden is not None and burden >= 60:
        lines.append("- La carga nutricional-sanitaria elevada justifica priorizar acceso a alimentos saludables y socios de prevención de enfermedades crónicas." if es else "- Elevated nutrition-health burden supports prioritizing healthy-food access and chronic-disease prevention partners.")
    if access is not None and access >= 60:
        lines.append("- La brecha de acceso elevada justifica priorizar acceso minorista, mercados móviles, distribución consciente del tránsito o intervenciones de acceso SNAP." if es else "- Elevated access-gap score supports prioritizing retail access, mobile markets, transit-aware distribution or SNAP-access interventions.")
    if production is not None and production >= 50:
        lines.append("- La oportunidad de producción es comparativamente fuerte; evalúe huertos comunitarios, invernaderos, hidroponía o pilotos de agregación local." if es else "- Production opportunity is comparatively strong; evaluate community garden, greenhouse, hydroponic or local aggregation pilots.")

    lines += ["", "## Acciones específicas para la audiencia" if es else "## Audience-specific actions"]
    lines += [f"- {item}" for item in actions]

    if es:
        lines += [
            "",
            "## Implementación por fases",
            "### Fase 1 — Validar y convocar",
            "- Confirme los datos Census y de acceso alimentario faltantes con socios locales antes de decisiones de financiación.",
            "- Convoque a residentes, consejos alimentarios, salud pública, tránsito y partes interesadas de desarrollo económico.",
            "### Fase 2 — Piloto",
            "- Seleccione un sitio usando el panel de evidencia, participación comunitaria, factibilidad del terreno y capacidad operativa.",
            "- Defina métricas iniciales: hogares alcanzados, puntos de venta participantes, participación, asequibilidad y referencias de salud.",
            "### Fase 3 — Medir y escalar",
            "- Publique métricas trimestrales de resultados y equidad.",
            "- Escale solo después de validar demanda, operaciones y beneficio comunitario.",
            "",
            "## Brechas de datos por cerrar",
            "- El puntaje de oportunidad de producción es un proxy y necesita datos de uso de suelo, zonificación, agua y idoneidad del sitio.",
        ]
    else:
        lines += [
            "",
            "## Phased implementation",
            "### Phase 1 — Validate and convene",
            "- Confirm missing Census and food-access inputs with local partners before funding decisions.",
            "- Convene residents, food councils, public health, transit and economic-development stakeholders.",
            "### Phase 2 — Pilot",
            "- Select one intervention site using the evidence panel, community input, land feasibility and operator capacity.",
            "- Define baseline metrics: households reached, healthy-food outlets engaged, participation, affordability and health-resource referrals.",
            "### Phase 3 — Measure and scale",
            "- Publish quarterly outcome and equity metrics.",
            "- Scale only after validating demand, operations and community benefit.",
            "",
            "## Data gaps to close",
            "- Production-opportunity scoring is currently a proxy and needs land-use, zoning, water and site-suitability inputs.",
        ]
    census_inputs = ["median_income", "poverty_rate", "no_vehicle_rate", "no_internet_rate"]
    if any(row.get(key) is None for key in census_inputs):
        lines.insert(-1, "- Faltan algunos datos Census de ingresos, pobreza, vehículos o internet en este extracto de demostración." if es else "- Some Census income, poverty, vehicle or internet inputs are missing in this demo extract.")
    return "\n".join(lines)


@app.post("/api/plan")
def plan(req: PlanRequest) -> dict[str, Any]:
    row = ROW_BY_ID.get(str(req.geography_id))
    if not row:
        raise HTTPException(status_code=404, detail="Geography not found")
    markdown = render_plan(row, req)
    return {
        "markdown": markdown,
        "provider": "template_fallback",
        "model": None,
        "label": "Deterministic evidence renderer — not Gemma output",
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{path:path}")
    def frontend(path: str = "") -> FileResponse:
        root = FRONTEND_DIST.resolve()
        target = (root / path).resolve()
        if root not in (target, *target.parents):
            raise HTTPException(status_code=404, detail="Not found")
        if path and target.exists() and target.is_file():
            return FileResponse(target)
        return FileResponse(root / "index.html")
