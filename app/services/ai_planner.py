"""Deterministic evidence-bound plan renderer (fallback) + optional Gemma.

Gemma path: uses an OpenAI-compatible endpoint (HF Inference Providers /
router) with model google/gemma-3-4b-it when HF_TOKEN / GEMMA_ENDPOINT_URL is
configured. If unavailable, falls back to a deterministic renderer built from
the same evidence pack. Fallback output is labeled template_fallback and is
never presented as Gemma output.
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SYSTEM_PROMPT = (ROOT / "prompts" / "development_plan_system.txt").read_text(encoding="utf-8")

STAKEHOLDERS = {
    "resident": "resident / community member",
    "community_org": "community organization / food council",
    "city_county": "city/county planner or official",
    "state": "state / economic-development official",
}

LANGS = {"en": "English", "es": "Spanish"}


def _fmt(v):
    return "N/A" if v in (None, "", "N/A") else (f"{v:g}" if isinstance(v, float) else str(v))


class DeterministicPlanner:
    """Template renderer over the evidence pack. No numbers invented: every
    figure is quoted from the pack; absent evidence renders as N/A."""

    provider = "template_fallback"

    def generate(self, pack, stakeholder="community_org", language="en"):
        geo = pack["geography"]
        ind = {i["id"]: i for i in pack["indicators"]}
        ds = pack["derived_scores"]
        aud = STAKEHOLDERS.get(stakeholder, stakeholder)
        es = language == "es"

        def pct(key):
            i = ind.get(key)
            return f"{_fmt(i['raw_value'])}% ({i['year']})" if i else "N/A"

        fss = ds["food_sovereignty_score"]["value"]
        lines = []
        geo_label = geo.get("name") or geo.get("id") or "unknown geography"
        title = f"Plan de Desarrollo de Soberanía Alimentaria — {geo_label}" if es else \
            f"Food Sovereignty Development Plan — {geo_label}"
        lines.append(f"# {title}")
        lines.append(f"*{aud} · {LANGS[language]} · generado del paquete de evidencia {pack['schema_version']} · metodología {pack['methodology']['version']}*" if es else
                     f"*Audience: {aud} · Language: {LANGS[language]} · Generated from evidence pack {pack['schema_version']} · methodology {pack['methodology']['version']} (prototype)*")

        ev = f"### Instantánea de evidencia" if es else "### 1. Evidence snapshot"
        lines.append(ev)
        rows = [
            ("Población / Population", _fmt(ind["population"]["raw_value"]) if "population" in ind else "N/A"),
            ("Tasa de pobreza / Poverty rate", pct("poverty_rate")),
            ("Ingreso mediano / Median income", f"${_fmt(ind['median_income']['raw_value'])}" if "median_income" in ind else "N/A"),
            ("Hogares sin vehículo / Households without vehicle", pct("no_vehicle_rate")),
            ("Inseguridad alimentaria (medida de necesidad) / Food insecurity (social-need measure)", pct("food_insecurity_social_need_rate")),
            ("Participación en SNAP (medida de necesidad) / SNAP participation (social-need measure)", pct("snap_participation_rate")),
            ("Prevalencia de diabetes / Diabetes prevalence", pct("diabetes_rate")),
            ("Puntaje de soberanía alimentaria (prototipo) / Food Sovereignty Score (prototype)", _fmt(fss)),
            ("Prioridad de intervención (prototipo) / Intervention priority (prototype)", _fmt(ds["intervention_priority_score"]["value"])),
        ]
        for k, v in rows:
            lines.append(f"- **{k}:** {v}")

        # Challenges / assets derived strictly from percentile signs
        need_scores = [(k, ds[k]["value"]) for k in
                       ("food_access_gap_score", "affordability_need_score",
                        "nutrition_health_burden_score", "resilience_risk_score")
                       if isinstance(ds[k]["value"], (int, float))]
        challenges = sorted([n for n in need_scores if n[1] >= 60], key=lambda x: -x[1])
        assets = [(k, v) for k, v in
                  (("production_opportunity_score", ds["production_opportunity_score"]["value"]),) +
                  tuple(need_scores if not challenges else challenges)
                  if isinstance(v, (int, float))]
        lines.append("### 2. Desafíos prioritarios" if es else "### 2. Priority challenges")
        if challenges:
            for k, v in challenges:
                lines.append(f"- {ds[k]['interpretation']} — puntaje {v:g} (percentil dentro del condado)" if es
                             else f"- {ds[k]['interpretation']} — score {v:g} (county percentile)")
        else:
            lines.append("- Ningún indicador derivado supera el percentil 60 en este pack; verificar los datos faltantes." if es
                         else "- No derived indicator exceeds the 60th percentile in this pack; review missing-data flags.")
        lines.append("### 3. Activos y oportunidades" if es else "### 3. Local assets / opportunities")
        if "production_opportunity_score" in ds and isinstance(ds["production_opportunity_score"]["value"], (int, float)):
            lines.append(f"- Oportunidad de producción local (percentil del condado): {ds['production_opportunity_score']['value']:g}" if es
                         else f"- Local production opportunity (county percentile): {ds['production_opportunity_score']['value']:g}")
        lines.append("- Datos públicos federales ya integrados (ACS, CDC PLACES, USDA SRAM) listos para propuestas." if es
                     else "- Federal public data already integrated (ACS, CDC PLACES, USDA SRAM) is grant-proposal ready.")

        if stakeholder == "resident":
            lines.append("### 4. Pasos prácticos" if es else "### 4. Practical steps")
            lines += [
                "- Localizar los minoristas SNAP autorizados más cercanos y horarios (datos del mapa)." if es else "- Locate the nearest SNAP-authorized retailers and their hours (see map data).",
                "- Contactar organizaciones comunitarias y bancos de alimentos del área para apoyo." if es else "- Contact area community organizations and food-assistance groups for support.",
                "- Explorar programas de beneficios elegibles (SNAP/WIC) y mercados de agricultores con incentivos." if es else "- Explore eligible benefit programs (SNAP/WIC) and incentive farmers markets.",
            ]
        elif stakeholder == "city_county":
            lines.append("### 4. Intervenciones recomendadas" if es else "### 4. Recommended interventions")
            lines += [
                "- Móvil mercado / mobile market pilot en tractos con alto índice de brecha de acceso (prioridad por percentil)." if es else "- Mobile-market pilot in tracts with the highest food-access-gap percentiles.",
                "- Huertos comunitarios en terrenos públicos, aprovechando la oportunidad de producción local." if es else "- Community gardens on public land, building on the local production-opportunity signal.",
                "- Mejorar transporte hacia minoristas: rutas y desbordes de paradas en hogares sin vehículo." if es else "- Improve retailer transit: routes and stop placement targeting households without vehicles.",
            ]
        elif stakeholder == "community_org":
            lines.append("### 4. Intervenciones recomendadas" if es else "### 4. Recommended interventions")
            lines += [
                "- Usar este pack de evidencia como base para propuestas USDA LFPP / CFP de planificación." if es else "- Use this evidence pack as the base for USDA LFPP/CFP planning proposals.",
                "- Campañas de inscripción a SNAP en tractos con alta necesidad de inseguridad alimentaria." if es else "- SNAP outreach campaigns in tracts with high food-insecurity social-need measures.",
                "- Coalición local de soberanía alimentaria con metas medibles (KPIs abajo)." if es else "- Local food-sovereignty coalition with measurable goals (KPIs below).",
            ]
        else:
            lines.append("### 4. Intervenciones recomendadas" if es else "### 4. Recommended interventions")
            lines += [
                "- Incentivos de capital para infraestructura de distribución de alimentos en zonas de alto riesgo/prioridad." if es else "- Capital incentives for food-distribution infrastructure in high-priority zones.",
                "- Integrar criterios de soberanía alimentaria en procesos de desarrollo económico del condado." if es else "- Integrate food-sovereignty criteria into county economic-development processes.",
            ]

        lines.append("### 5. Fases de implementación" if es else "### 5. Implementation phases")
        lines += [
            "- **Fase 1 (0-6 meses):** validación de datos locales, alianzas, línea base de KPIs." if es else "- **Phase 1 (0-6 months):** local data validation, partnerships, KPI baseline.",
            "- **Fase 2 (6-18 meses):** lanzar 1-2 intervenciones piloto en tractos prioritarios." if es else "- **Phase 2 (6-18 months):** launch 1-2 pilot interventions in priority tracts.",
            "- **Fase 3 (18-36 meses):** escalar lo que funcione, evaluar contra KPIs, buscar financiamiento recurrente." if es else "- **Phase 3 (18-36 months):** scale what works, evaluate against KPIs, secure recurring funding.",
        ]
        lines.append("### 6. Socios / KPIs sugeridos" if es else "### 6. Partners / suggested KPIs")
        lines += [
            "- Socios: agencias del condado, consejos alimentarios, minoristas SNAP, distritos escolares, bancos de alimentos." if es else "- Partners: county agencies, food councils, SNAP retailers, school districts, food banks.",
            "- KPIs: % hogares a <10 min de producto fresco; tasa de participación SNAP; # de nuevos puntos de venta/huertos." if es else "- KPIs: % households within 10 min of fresh produce; SNAP participation rate; count of new retail/garden sites.",
        ]
        lines.append("### 7. Riesgos y supuestos" if es else "### 7. Risks & assumptions")
        lines += [
            "- Las puntuaciones compuestas son metodología de prototipo; no inferir causalidad de las asociaciones." if es else "- Composite scores are prototype methodology; associations here are not causal claims.",
            "- Los datos de PLACES son estimaciones modeladas; validar con fuentes locales antes de decisiones de capital." if es else "- PLACES measures are model-based estimates; validate with local sources before capital decisions.",
        ]
        if pack["missing_data"]:
            lines.append("### 8. Datos faltantes" if es else "### 8. Missing data")
            for m in pack["missing_data"]:
                lines.append(f"- {m['label']}: no disponible — recolectar antes de decidir." if es else f"- {m['label']}: not available — collect before deciding.")
        src_names = sorted({s.get("source_id", "") for s in pack.get("sources", []) if s.get("source_id")})
        lines.append("### 9. Fuentes / vintage" if es else "### 9. Sources / data vintages")
        lines.append("- " + "; ".join(f"{s} ({VINTAGE.get(s, s)})" for s in src_names) if src_names
                     else "- " + "fuentes: ver registro de fuentes" if es else "- sources: see source registry")
        lines.append(f"\n---\n*Nota de proveniencia: generado por el renderizador determinista de NourishOS (`template_fallback`), no por un modelo de Gemma.*" if es else
                     f"\n---\n*Provenance note: generated by the NourishOS deterministic renderer (`template_fallback`), not by a Gemma model.*")
        return "\n".join(lines), {"provider": self.provider, "model": None}


class GemmaPlanner:
    """Evidence-bound Gemma 3 4B IT via OpenAI-compatible endpoint."""

    def __init__(self):
        self.model = os.getenv("GEMMA_MODEL", "google/gemma-3-4b-it")
        self.endpoint = os.getenv("GEMMA_ENDPOINT_URL") or (
            "https://router.huggingface.co/v1/chat/completions" if os.getenv("HF_TOKEN") else None)
        self.token = os.getenv("HF_TOKEN") or os.getenv("GEMMA_API_KEY")
        self.available = bool(self.endpoint and self.token)

    def generate(self, pack, stakeholder="community_org", language="en"):
        if not self.available:
            raise RuntimeError("Gemma not configured")
        import requests
        resp = requests.post(
            self.endpoint,
            headers={"Authorization": f"Bearer {self.token}"},
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": (
                        f"Stakeholder: {STAKEHOLDERS.get(stakeholder, stakeholder)}. "
                        f"Language: {LANGS.get(language, language)}. "
                        f"Evidence pack JSON (use ONLY this data):\n{json.dumps(pack, ensure_ascii=False)}")},
                ],
                "max_tokens": 1200,
                "temperature": 0.3,
            },
            timeout=120,
        )
        resp.raise_for_status()
        text = resp.json()["choices"][0]["message"]["content"]
        return text, {"provider": "gemma", "model": self.model}


_LOCAL_GEMMA = {}


class LocalGemmaPlanner:
    """Evidence-bound local Gemma inference using Transformers on CPU/GPU.

    The default is google/gemma-3-1b-it so hackathon judges can run the path
    without a hosted-inference bill. Set GEMMA_LOCAL_MODEL to a larger local
    Gemma variant when hardware permits.
    """

    provider = "gemma_local"

    def __init__(self):
        self.model = os.getenv("GEMMA_LOCAL_MODEL", "google/gemma-3-1b-it")
        self.available = os.getenv("GEMMA_PROVIDER") == "local"

    def _load(self):
        if "bundle" not in _LOCAL_GEMMA:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
            token = os.getenv("HF_TOKEN")
            tokenizer = AutoTokenizer.from_pretrained(self.model, token=token)
            model = AutoModelForCausalLM.from_pretrained(
                self.model,
                token=token,
                torch_dtype="auto",
                low_cpu_mem_usage=True,
            )
            model.eval()
            _LOCAL_GEMMA["bundle"] = (tokenizer, model, torch)
        return _LOCAL_GEMMA["bundle"]

    def generate(self, pack, stakeholder="community_org", language="en"):
        if not self.available:
            raise RuntimeError("local Gemma not configured")
        try:
            return self._generate_local(pack, stakeholder, language)
        except Exception as exc:  # noqa: BLE001 - inference must degrade to the truthful fallback
            text, meta = DeterministicPlanner().generate(pack, stakeholder, language)
            meta["gemma_error"] = f"{exc.__class__.__name__}: local Gemma unavailable"
            return text, meta

    def _generate_local(self, pack, stakeholder="community_org", language="en"):
        tokenizer, model, torch = self._load()
        compact = {
            "schema_version": pack.get("schema_version"),
            "geography": pack.get("geography"),
            "methodology": pack.get("methodology"),
            "indicators": pack.get("indicators"),
            "derived_scores": pack.get("derived_scores"),
            "missing_data": pack.get("missing_data"),
            "sources": pack.get("sources"),
            "caveats": pack.get("caveats"),
        }
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": (
                f"Stakeholder: {STAKEHOLDERS.get(stakeholder, stakeholder)}. "
                f"Language: {LANGS.get(language, language)}. "
                "Write a concise evidence-bound development plan in Markdown. "
                "Use only numeric values present in this evidence pack; render missing values as N/A.\n"
                f"Evidence pack JSON:\n{json.dumps(compact, ensure_ascii=False)}")},
        ]
        inputs = tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            return_tensors="pt",
            return_dict=True,
        )
        with torch.inference_mode():
            output = model.generate(
                **inputs,
                max_new_tokens=int(os.getenv("GEMMA_MAX_NEW_TOKENS", "700")),
                do_sample=True,
                temperature=0.3,
                top_p=0.9,
            )
        text = tokenizer.decode(output[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True).strip()
        return text, {"provider": self.provider, "model": self.model}


def get_planner():
    """Return (planner, status). Falls back to deterministic renderer."""
    mode = os.getenv("GEMMA_PROVIDER", "disabled")
    if mode == "local":
        p = LocalGemmaPlanner()
        return p, f"gemma local ({p.model})"
    if mode == "huggingface" or mode == "endpoint":
        p = GemmaPlanner()
        if p.available:
            try:
                return p, f"gemma ({p.model})"
            except Exception:
                pass
    return DeterministicPlanner(), "template_fallback (Gemma not configured; set GEMMA_PROVIDER=local or huggingface + HF_TOKEN to enable)"
