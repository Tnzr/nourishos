"""Evidence-bound outreach packet generation for the hackathon prototype.

The records in SEEDED_TARGETS are demonstration seeds, not verified CRM contacts.
They intentionally omit personal emails, phone numbers and automated sending. The
artifact boundary is important: NourishOS prepares a reviewable investment thesis,
petition draft and flyer; a human must verify targets and approve outreach.
"""
import textwrap
from datetime import datetime, timezone
from html import escape
from urllib.parse import quote

import qrcode

from app.services.campaigns import append_query_params, build_campaign_links

SCHEMA_VERSION = "nourishos.outreach.v1"

SCENARIOS = [
    {
        "id": "community_garden_activation",
        "label": "Community garden + distribution activation",
        "capital_cost_low_usd": 35_000,
        "capital_cost_high_usd": 85_000,
        "time_to_launch": "3-6 months",
        "benefit_weight": 0.72,
        "best_for": "smaller tracts, strong local organizing capacity and visible vacant/underused land",
    },
    {
        "id": "mobile_market_connector",
        "label": "Mobile market + healthy retail connector",
        "capital_cost_low_usd": 90_000,
        "capital_cost_high_usd": 180_000,
        "time_to_launch": "4-8 months",
        "benefit_weight": 1.0,
        "best_for": "tracts with high access burden, low vehicle access or fragmented healthy retail",
    },
    {
        "id": "controlled_environment_workforce_pilot",
        "label": "Greenhouse/hydroponic workforce pilot",
        "capital_cost_low_usd": 250_000,
        "capital_cost_high_usd": 650_000,
        "time_to_launch": "9-18 months",
        "benefit_weight": 1.35,
        "best_for": "higher-production-opportunity tracts where workforce and supply resilience matter",
    },
]

SEEDED_TARGETS = [
    {
        "id": "county_economic_development",
        "name": "Miami-Dade County economic development office",
        "type": "government / economic development institution",
        "role": "County incentives, small-business coordination, land-use navigation and pilot sponsorship",
        "fit_hint": "production_opportunity",
    },
    {
        "id": "city_planning_department",
        "name": "Municipal planning and zoning department",
        "type": "government / city-county official",
        "role": "Site permissibility, permitting pathway, public-land activation and comprehensive-plan alignment",
        "fit_hint": "access_need",
    },
    {
        "id": "feeding_south_florida",
        "name": "Feeding South Florida",
        "type": "NGO / food bank network",
        "role": "Food distribution infrastructure, community-site relationships and emergency-food operations",
        "fit_hint": "health_need",
    },
    {
        "id": "florida_impact",
        "name": "Florida Impact",
        "type": "NGO / anti-hunger policy advocate",
        "role": "Statewide nutrition-policy advocacy, benefit access and coalition amplification",
        "fit_hint": "access_need",
    },
    {
        "id": "health_foundation_south_florida",
        "name": "Health Foundation of South Florida",
        "type": "NGO / place-based health investor",
        "role": "Health-equity investment, neighborhood wellbeing initiatives and evaluation support",
        "fit_hint": "health_need",
    },
    {
        "id": "community_food_council",
        "name": "Local food policy council or neighborhood coalition",
        "type": "community organizer network",
        "role": "Resident governance, petition legitimacy, listening sessions and volunteer mobilization",
        "fit_hint": "population",
    },
]


def _f(value):
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _mean(values):
    vals = [v for v in values if v is not None]
    return round(sum(vals) / len(vals), 1) if vals else None


def _money(value):
    if value >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    return f"${round(value / 1000):,}k"


def tract_label(geoid: str) -> str:
    suffix = str(geoid)[-6:]
    if len(suffix) == 6:
        return f"Miami-Dade Census Tract {suffix[:4]}.{suffix[4:]}"
    return f"Miami-Dade Census Tract {geoid}"


def _scenario_metrics(benefit_index, population):
    pop_factor = max(0.4, min(2.0, (population or 2500.0) / 2500.0))
    rows = []
    for scenario in SCENARIOS:
        midpoint = (scenario["capital_cost_low_usd"] + scenario["capital_cost_high_usd"]) / 2
        impact_units = (benefit_index / 100.0) * pop_factor * scenario["benefit_weight"] * 100.0
        benefit_cost_index = round(impact_units / max(midpoint / 100_000.0, 0.1), 1)
        rows.append({
            **scenario,
            "capital_cost_midpoint_usd": int(midpoint),
            "capital_cost_label": f"{_money(scenario['capital_cost_low_usd'])}-{_money(scenario['capital_cost_high_usd'])}",
            "benefit_cost_index": benefit_cost_index,
        })
    return rows


def _select_scenario(scenarios, access_gap, affordability, opportunity, population):
    if (opportunity or 0) >= 68 and (population or 0) >= 2500:
        sid = "controlled_environment_workforce_pilot"
    elif max(access_gap or 0, affordability or 0) >= 60:
        sid = "mobile_market_connector"
    else:
        sid = "community_garden_activation"
    selected = next(s for s in scenarios if s["id"] == sid)
    return {
        **selected,
        "fit_reason": (
            f"Selected because access gap is {access_gap if access_gap is not None else 'N/A'}, "
            f"affordability need is {affordability if affordability is not None else 'N/A'}, "
            f"production opportunity is {opportunity if opportunity is not None else 'N/A'}, "
            f"and population is {int(population):,}." if population else
            "Selected from the strongest available need and opportunity dimensions; population is unavailable."
        ),
    }


def _fmt_score(value):
    return value if value is not None else "N/A"


def _target_match_reasons(target, access_gap, affordability, health, opportunity, population):
    hint = target["fit_hint"]
    if hint == "production_opportunity":
        return [
            f"Production opportunity is {_fmt_score(opportunity)}/100, so economic-development coordination can test incentives, sites and implementation pathways.",
            "The party role covers business development, land-use navigation or pilot sponsorship rather than resident representation.",
        ]
    if hint == "access_need":
        return [
            f"Access gap is {_fmt_score(access_gap)}/100 and affordability need is {_fmt_score(affordability)}/100, so food-access operations or benefit-access advocacy may be relevant.",
            "The party role can help verify lived access constraints before any intervention is proposed externally.",
        ]
    if hint == "health_need":
        return [
            f"Nutrition-health burden is {_fmt_score(health)}/100, making health-equity implementation, distribution or evaluation support relevant.",
            "The party role is complementary to public agencies and does not replace resident consent or clinical evidence.",
        ]
    return [
        f"Population is {int(population):,}." if population is not None else "Population is unavailable.",
        "Community organization is needed to validate priorities, recruit participants and keep petition or listening-session claims legitimate.",
    ]


def _rank_targets(access_gap, affordability, health, opportunity, population):
    hints = {
        "production_opportunity": opportunity or 0,
        "access_need": max(access_gap or 0, affordability or 0),
        "health_need": health or 0,
        "population": min((population or 0) / 50.0, 100.0),
    }
    ranked = []
    for target in SEEDED_TARGETS:
        fit = round(45.0 + 0.55 * hints.get(target["fit_hint"], 0), 1)
        ranked.append({
            **target,
            "fit_score": min(fit, 100.0),
            "match_reasons": _target_match_reasons(target, access_gap, affordability, health, opportunity, population),
            "why_now": (
                f"Relevant because this tract shows access gap {access_gap if access_gap is not None else 'N/A'}, "
                f"affordability need {affordability if affordability is not None else 'N/A'}, "
                f"nutrition-health burden {health if health is not None else 'N/A'}, and production "
                f"opportunity {opportunity if opportunity is not None else 'N/A'}."
            ),
            "verification_required": True,
            "seeded_demo_record": True,
        })
    return sorted(ranked, key=lambda item: item["fit_score"], reverse=True)


def _qr_matrix(data: str):
    qr = qrcode.QRCode(border=0, box_size=1)
    qr.add_data(data)
    qr.make(fit=True)
    return qr.get_matrix()


def qr_svg(data: str, size: int = 180, dark: str = "#10231d", light: str = "#f7f4df") -> str:
    matrix = _qr_matrix(data)
    scale = size / len(matrix)
    rects = []
    for y, row in enumerate(matrix):
        for x, filled in enumerate(row):
            if filled:
                rects.append(
                    f'<rect x="{x * scale:.2f}" y="{y * scale:.2f}" width="{scale:.2f}" height="{scale:.2f}"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
        f'<rect width="100%" height="100%" fill="{light}"/>'
        f'<g fill="{dark}">{"".join(rects)}</g></svg>'
    )


FLYER_COPY = {
    "en": {
        "eyebrow": "NOURISHOS COMMUNITY ACTION",
        "headline": "Turn local food need into local opportunity",
        "need": "need",
        "opportunity": "opportunity",
        "poverty_rate_label": "poverty rate",
        "poverty_rate_unavailable": "poverty rate unavailable",
        "bullet_access": "Unmet food-access need and local production leverage coincide in this tract.",
        "evidence_snapshot": "Evidence snapshot",
        "median_income": "median income",
        "median_income_unavailable": "median income unavailable",
        "residents_below_poverty": "residents below poverty",
        "poverty_count_unavailable": "poverty count unavailable",
        "scenario_bullet_prefix": "Prototype benefit-cost screening favors",
        "bullet_coordination": "Residents, organizers, NGOs and officials can coordinate one bounded pilot.",
        "recommended_pilot": "Recommended pilot",
        "planning_cost_range": "Planning cost range",
        "launch_horizon": "Launch horizon",
        "scan_line_1": "Scan to review the evidence",
        "scan_line_2": "and report local need",
        "or_open": "Or open:",
        "review": "Human review required before distribution or outreach.",
        "prototype": "Prototype planning aid, not a funding commitment.",
        "evidence": "Evidence: USDA, Census/ACS, CDC PLACES and FEMA NRI · normalized 0-100",
    },
    "es": {
        "eyebrow": "ACCIÓN COMUNITARIA NOURISHOS",
        "headline": "Convierta la necesidad alimentaria local en oportunidad local",
        "need": "necesidad",
        "opportunity": "oportunidad",
        "poverty_rate_label": "tasa de pobreza",
        "poverty_rate_unavailable": "tasa de pobreza no disponible",
        "bullet_access": "El acceso insuficiente a alimentos y la producción local coinciden en esta zona.",
        "evidence_snapshot": "Resumen de evidencia",
        "median_income": "ingreso mediano",
        "median_income_unavailable": "ingreso mediano no disponible",
        "residents_below_poverty": "residentes en situación de pobreza",
        "poverty_count_unavailable": "dato de pobreza no disponible",
        "scenario_bullet_prefix": "La evaluación beneficio-costo del prototipo favorece",
        "bullet_coordination": "Residentes, organizadores, ONG y funcionarios pueden coordinar un piloto acotado.",
        "recommended_pilot": "Piloto recomendado",
        "planning_cost_range": "Rango de costo de planificación",
        "launch_horizon": "Horizonte de lanzamiento",
        "scan_line_1": "Escanee para revisar la evidencia",
        "scan_line_2": "y reportar necesidades locales",
        "or_open": "O abra:",
        "review": "Se requiere revisión humana antes de distribuir o difundir.",
        "prototype": "Herramienta prototipo de planificación, no un compromiso de financiamiento.",
        "evidence": "Evidencia: USDA, Census/ACS, CDC PLACES y FEMA NRI · normalizada 0-100",
    },
    "ht": {
        "eyebrow": "AKSYON KOMINOTÈ NOURISHOS",
        "headline": "Transfòme bezwen manje lokal la an opòtinite lokal",
        "need": "bezwen",
        "opportunity": "opòtinite",
        "poverty_rate_label": "pousantaj povrete",
        "poverty_rate_unavailable": "pousantaj povrete pa disponib",
        "bullet_access": "Nan zòn sa a, gen bezwen aksè manje ki poko satisfè ak kapasite pwodiksyon lokal.",
        "evidence_snapshot": "Rezime prèv",
        "median_income": "revni medyan",
        "median_income_unavailable": "revni medyan pa disponib",
        "residents_below_poverty": "rezidan ki anba liy povrete",
        "poverty_count_unavailable": "done sou povrete pa disponib",
        "scenario_bullet_prefix": "Evalyasyon benefis-depans preliminè pwototip la favorize",
        "bullet_coordination": "Rezidan, òganizatè, ONG ak otorite ka kowòdone yon pilòt ki gen limit klè.",
        "recommended_pilot": "Pilòt yo rekòmande",
        "planning_cost_range": "Entèval depans planifikasyon",
        "launch_horizon": "Delè lansman",
        "scan_line_1": "Eskane pou w revize prèv yo",
        "scan_line_2": "epi rapòte bezwen lokal yo",
        "or_open": "Oswa ouvri:",
        "review": "Yon moun dwe revize li anvan distribisyon oswa kontak.",
        "prototype": "Zouti planifikasyon pwototip, pa yon angajman finansman.",
        "evidence": "Prèv: USDA, Census/ACS, CDC PLACES ak FEMA NRI · nòmalize 0-100",
    },
}

SCENARIO_LABELS = {
    "en": {scenario["id"]: scenario["label"] for scenario in SCENARIOS},
    "es": {
        "community_garden_activation": "Activación de jardín comunitario y distribución",
        "mobile_market_connector": "Mercado móvil y comercio saludable",
        "controlled_environment_workforce_pilot": "Piloto de invernadero e hidroponía",
    },
    "ht": {
        "community_garden_activation": "Aktivasyon jaden kominotè ak distribisyon",
        "mobile_market_connector": "Mache mobil ak konektè komès manje an sante",
        "controlled_environment_workforce_pilot": "Pilòt ser/idwoponik pou travayè",
    },
}

TIME_TO_LAUNCH_LABELS = {
    "en": {},
    "es": {"3-6 months": "3-6 meses", "4-8 months": "4-8 meses", "9-18 months": "9-18 meses"},
    "ht": {"3-6 months": "3-6 mwa", "4-8 months": "4-8 mwa", "9-18 months": "9-18 mwa"},
}

FLYER_LANGUAGE_OPTIONS = [
    {"id": "en", "label": "English"},
    {"id": "es", "label": "Español"},
    {"id": "ht", "label": "Kreyòl ayisyen"},
]


def localized_flyer_content(packet, language="en"):
    language = (language or "en").lower()
    if language not in FLYER_COPY:
        language = "en"
    copy = FLYER_COPY[language]
    thesis = packet["investment_thesis"]
    scenario = thesis["recommended_scenario"]
    scenario_label = SCENARIO_LABELS[language].get(scenario["id"], scenario["label"])
    need = thesis.get("need_index")
    opportunity = thesis.get("production_opportunity")
    poverty_rate = thesis.get("poverty_rate")
    poverty_count = thesis.get("estimated_high_need_residents")
    median_income = thesis.get("median_income")
    poverty_label = (
        f"{int(poverty_count):,} {copy['residents_below_poverty']}"
        if poverty_count is not None else copy["poverty_count_unavailable"]
    )
    income_label = (
        f"{copy['median_income']} ${int(median_income):,}"
        if median_income is not None else copy["median_income_unavailable"]
    )
    poverty_rate_label = (
        f"{poverty_rate:.1f}% {copy['poverty_rate_label']}"
        if poverty_rate is not None else copy["poverty_rate_unavailable"]
    )
    stats = [
        f"{copy['need']} {need if need is not None else 'N/A'}/100",
        f"{copy['opportunity']} {opportunity if opportunity is not None else 'N/A'}/100",
        poverty_rate_label,
    ]
    bullets = [
        copy["bullet_access"],
        f"{copy['evidence_snapshot']}: {income_label}; {poverty_label}.",
        f"{copy['scenario_bullet_prefix']} {scenario_label.lower()}.",
        copy["bullet_coordination"],
    ]
    scan_url = append_query_params(packet["flyer"]["qr_target_url"], {"lang": language})
    fallback_url = append_query_params(packet.get("campaign", {}).get("human_readable_fallback_url", scan_url), {"lang": language})
    return language, copy, scenario_label, stats, bullets, scan_url, fallback_url


def flyer_svg(packet, language: str = "en") -> str:
    tract = escape(packet["region_label"])
    language, copy, scenario_label, stats, bullets_content, qr_data, fallback_url = localized_flyer_content(packet, language)
    matrix = _qr_matrix(qr_data)
    qr_size = 118
    scale = qr_size / len(matrix)
    qr_rects = []
    for y, row in enumerate(matrix):
        for x, filled in enumerate(row):
            if filled:
                qr_rects.append(
                    f'<rect x="{610 + x * scale:.2f}" y="{438 + y * scale:.2f}" width="{scale:.2f}" height="{scale:.2f}"/>'
                )
    stat_lines = textwrap.wrap(" · ".join(str(s) for s in stats[:3]), width=65, max_lines=2, placeholder="…")
    while len(stat_lines) < 2:
        stat_lines.append("")
    headline_lines = textwrap.wrap(copy["headline"], width=34, max_lines=2, placeholder="…")
    while len(headline_lines) < 2:
        headline_lines.append("")
    fallback_lines = textwrap.wrap(fallback_url, width=78, break_long_words=True, break_on_hyphens=False)
    fallback_texts = "".join(
        f'<text x="64" y="{832 + idx * 16}" font-family="Arial, sans-serif" font-size="13" fill="#b7e39a">{escape(line)}</text>\n  '
        for idx, line in enumerate(fallback_lines)
    )
    review_y = max(876, 832 + len(fallback_lines) * 16 + 14)
    prototype_y = review_y + 26
    evidence_y = prototype_y + 30
    bullet_lines = []
    for item in bullets_content[:4]:
        wrapped = textwrap.wrap("• " + item, width=56, max_lines=2, placeholder="…")
        bullet_lines.extend(wrapped[:2])
    scenario_font_size = 29 if len(scenario_label) <= 40 else 25
    launch_label = TIME_TO_LAUNCH_LABELS.get(language, {}).get(
        packet["investment_thesis"]["recommended_scenario"]["time_to_launch"],
        packet["investment_thesis"]["recommended_scenario"]["time_to_launch"],
    )
    bullets = "".join(
        f'<text x="64" y="{382 + idx * 27}" font-size="18" fill="#f7f4df">{escape(line)}</text>'
        for idx, line in enumerate(bullet_lines[:8])
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="980" viewBox="0 0 760 980" xml:lang="{language}">
  <rect width="760" height="980" fill="#10231d"/>
  <rect x="28" y="28" width="704" height="924" rx="28" fill="#173c2d" stroke="#b7e39a" stroke-width="4"/>
  <text x="64" y="105" font-family="Arial, sans-serif" font-size="28" fill="#b7e39a" font-weight="700">{escape(copy["eyebrow"])}</text>
  <text x="64" y="155" font-family="Arial, sans-serif" font-size="34" fill="#f7f4df" font-weight="800">{escape(headline_lines[0])}</text>
  <text x="64" y="197" font-family="Arial, sans-serif" font-size="34" fill="#f7f4df" font-weight="800">{escape(headline_lines[1])}</text>
  <text x="64" y="238" font-family="Arial, sans-serif" font-size="23" fill="#f7f4df">{escape(tract)}</text>
  <rect x="64" y="260" width="632" height="66" rx="14" fill="#f7f4df"/>
  <text x="86" y="286" font-family="Arial, sans-serif" font-size="17" fill="#173c2d" font-weight="700">{escape(stat_lines[0])}</text>
  <text x="86" y="311" font-family="Arial, sans-serif" font-size="17" fill="#173c2d" font-weight="700">{escape(stat_lines[1])}</text>
  {bullets}
  <text x="64" y="610" font-family="Arial, sans-serif" font-size="25" fill="#b7e39a" font-weight="700">{escape(copy["recommended_pilot"])}</text>
  <text x="64" y="654" font-family="Arial, sans-serif" font-size="{scenario_font_size}" fill="#f7f4df" font-weight="800">{escape(scenario_label)}</text>
  <text x="64" y="696" font-family="Arial, sans-serif" font-size="18" fill="#f7f4df">{escape(copy["planning_cost_range"])}: {escape(packet["investment_thesis"]["recommended_scenario"]["capital_cost_label"])}</text>
  <text x="64" y="724" font-family="Arial, sans-serif" font-size="18" fill="#f7f4df">{escape(copy["launch_horizon"])}: {escape(launch_label)}</text>
  <text x="64" y="762" font-family="Arial, sans-serif" font-size="23" fill="#f7f4df" font-weight="700">{escape(copy["scan_line_1"])}</text>
  <text x="64" y="798" font-family="Arial, sans-serif" font-size="23" fill="#f7f4df" font-weight="700">{escape(copy["scan_line_2"])}</text>
  <text x="64" y="814" font-family="Arial, sans-serif" font-size="13" fill="#b7e39a">{escape(copy["or_open"])}</text>
  {fallback_texts}<rect x="598" y="426" width="142" height="142" rx="12" fill="#f7f4df"/>
  <g fill="#10231d">{"".join(qr_rects)}</g>
  <text x="64" y="{review_y}" font-family="Arial, sans-serif" font-size="17" fill="#f7f4df">{escape(copy["review"])}</text>
  <text x="64" y="{prototype_y}" font-family="Arial, sans-serif" font-size="17" fill="#f7f4df">{escape(copy["prototype"])}</text>
  <text x="64" y="{evidence_y}" font-family="Arial, sans-serif" font-size="16" fill="#b7e39a">{escape(copy["evidence"])}</text>
</svg>'''


def build_outreach_packet(row, base_url: str):
    geoid = str(row["geography_id"])
    access_gap = _f(row.get("score_food_access_gap_score"))
    affordability = _f(row.get("score_affordability_need_score"))
    health = _f(row.get("score_nutrition_health_burden_score"))
    opportunity = _f(row.get("score_production_opportunity_score"))
    priority = _f(row.get("score_intervention_priority_score"))
    population = _f(row.get("population"))
    poverty_count = _f(row.get("poverty_count"))
    poverty_rate = _f(row.get("poverty_rate"))
    median_income = _f(row.get("median_income"))
    need_index = _mean([access_gap, affordability, health])
    benefit_index = round(0.6 * (need_index or 0) + 0.4 * (opportunity or 0), 1) if need_index is not None and opportunity is not None else None
    scenarios = _scenario_metrics(benefit_index or 0, population or 0)
    selected = _select_scenario(scenarios, access_gap, affordability, opportunity, population)
    label = tract_label(geoid)
    deep_link = f"{base_url.rstrip('/')}/?geoid={quote(geoid)}&tab=leads"
    campaign = build_campaign_links(geoid, base_url)
    qr_target = campaign.get("scan_tracking_url") or campaign["qr_target_url"]
    petition_goal = int(max(100, min(750, (population or 3000) * 0.04)))
    poverty_label = f"{int(poverty_count):,} residents below poverty" if poverty_count is not None else "poverty count unavailable"
    income_label = f"median income ${int(median_income):,}" if median_income is not None else "median income unavailable"
    poverty_rate_label = f"{poverty_rate:.1f}% poverty rate" if poverty_rate is not None else "poverty rate unavailable"

    stats = [
        f"need {need_index if need_index is not None else 'N/A'}/100",
        f"opportunity {opportunity if opportunity is not None else 'N/A'}/100",
        poverty_rate_label,
    ]
    bullets = [
        f"Unmet food-access need and local production leverage coincide in this tract.",
        f"Evidence snapshot: {income_label}; {poverty_label}.",
        f"Prototype benefit-cost screening favors {selected['label'].lower()}.",
        "Residents, organizers, NGOs and officials can coordinate one bounded pilot.",
    ]

    thesis_headline = (
        f"Convert unmet food demand into a bounded local-food pilot in {label}"
    )
    email_markdown = f"""Subject: Evidence-based food sovereignty pilot opportunity in {label}

Hello,

NourishOS has identified {label} as a priority candidate for a bounded local-food investment. The prototype evidence shows need {need_index if need_index is not None else 'N/A'}/100, production opportunity {opportunity if opportunity is not None else 'N/A'}/100, and intervention priority {priority if priority is not None else 'N/A'}/100.

Recommended pilot: {selected['label']} ({selected['capital_cost_label']}, launch horizon {selected['time_to_launch']}).

Why this is worth reviewing:
- {bullets[0]}
- {bullets[1]}
- The benefit-cost comparison is a transparent screening heuristic, not a funding commitment.

Requested next step: a 30-minute verification meeting with community representatives, the appropriate public agency, and one implementation partner before any outreach or funding decision.

Evidence link: {deep_link}
"""
    petition_body = f"""We, residents and supporters of {label}, ask public agencies, economic-development institutions, NGOs and community organizations to jointly review a bounded food sovereignty pilot for this tract.

The prototype evidence indicates need {need_index if need_index is not None else 'N/A'}/100 and production opportunity {opportunity if opportunity is not None else 'N/A'}/100. The recommended scenario is {selected['label']} with an illustrative planning cost range of {selected['capital_cost_label']} and launch horizon of {selected['time_to_launch']}.

This petition asks for verification, a public listening session and a feasibility review — not automatic funding. All figures must be validated with current local data and community consent before implementation.
"""
    targets = _rank_targets(access_gap, affordability, health, opportunity, population)
    packet = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "geography_id": geoid,
        "region_label": label,
        "deep_link": deep_link,
        "campaign": campaign,
        "human_review_required": True,
        "autonomy_boundary": (
            "NourishOS generates reviewable drafts and campaign artifacts only. It does not send outreach, "
            "submit petitions, contact officials or publish marketing without human verification and approval."
        ),
        "investment_thesis": {
            "headline": thesis_headline,
            "need_index": need_index,
            "production_opportunity": opportunity,
            "intervention_priority": priority,
            "population": population,
            "estimated_high_need_residents": poverty_count,
            "poverty_rate": poverty_rate,
            "median_income": median_income,
            "benefit_index": benefit_index,
            "recommended_scenario": selected,
            "scenario_comparison": scenarios,
            "cost_note": (
                "Capital ranges are illustrative planning assumptions for hackathon screening, not vendor quotes "
                "or validated local construction/operating estimates."
            ),
            "benefit_note": (
                "Benefit-cost index compares evidence-weighted need, opportunity and population scale against "
                "capital-cost magnitude. It is a relative prioritization signal, not a monetized ROI forecast."
            ),
        },
        "targets": targets,
        "outreach": {
            "email_subject": f"Evidence-based food sovereignty pilot opportunity in {label}",
            "email_markdown": email_markdown,
            "call_script": (
                f"Introduce the evidence for {label}, state the recommended {selected['label']} scenario, "
                "ask who owns verification, and request a 30-minute triage meeting with community representation."
            ),
            "meeting_ask": "30-minute evidence verification and pilot-fit meeting",
        },
        "petition": {
            "title": f"Review a food sovereignty pilot for {label}",
            "summary": f"Ask institutions to verify evidence and evaluate {selected['label'].lower()} with residents.",
            "body_markdown": petition_body,
            "goal_signatures": petition_goal,
            "approval_required_before_submission": True,
        },
        "flyer": {
            "headline": "Turn local food need into local opportunity",
            "subheadline": label,
            "bullets": bullets,
            "stats": stats,
            "call_to_action": "Scan to review the evidence and report local need",
            "qr_target_url": qr_target,
            "qr_svg": qr_svg(qr_target),
            "svg_url": f"/api/outreach/{quote(geoid)}/flyer.svg",
            "localized_svg_urls": {
                option["id"]: f"/api/outreach/{quote(geoid)}/flyer.svg?lang={option['id']}"
                for option in FLYER_LANGUAGE_OPTIONS
            },
            "language_options": FLYER_LANGUAGE_OPTIONS,
            "translation_boundary": "Spanish and Haitian Creole flyer copy is a machine-assisted draft requiring native-speaker/community review before print distribution.",
            "theme": "community-green",
        },
    }
    return packet
