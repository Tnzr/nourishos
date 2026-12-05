"""Local deterministic plans. This module never sends evidence to a service."""
from dataclasses import dataclass
import os

AUDIENCES = {"community_organization": "Community organization / food council", "city_county_planner": "City / county planner"}
ACTIONS = {
    "community_organization": {
        "priority": "Co-design access outreach and a locally verified service inventory with residents. County signals frame questions; they do not identify households or neighborhoods.",
        "actions": "Assess a resident-led mobile-market or benefits-navigation concept after confirming gaps. Explore producer-to-community purchasing only after verifying interest, affordability and cultural suitability.",
        "partners": "Resident groups, food councils, assistance nonprofits, local growers and public-health staff. These are partner types, not existing partnerships.",
        "metrics": "Track resident-reported travel barriers, outreach participation, verified referrals and participant feedback. Establish baselines and targets together; no targets are asserted here.",
    },
    "city_county_planner": {
        "priority": "Commission a current neighborhood-scale access and asset audit before allocating funds. Review transport, procurement and land-use barriers with community representatives.",
        "actions": "Compare a transit-access pilot, public procurement pathway and distribution-continuity assessment. Evaluate land, water, zoning, costs and community consent before considering production projects.",
        "partners": "Planning, transit, emergency management, procurement and public-health departments; residents; nonprofit and producer networks. No endorsement or commitment is implied.",
        "metrics": "Track verified service coverage, travel burden, procurement participation and continuity readiness. Set budgets and success thresholds only after feasibility review.",
    },
}


@dataclass(frozen=True)
class PlanResult:
    markdown: str
    generation_mode: str = "template_fallback"
    provider_status: str = "Gemma disabled; deterministic evidence rendering"


def generate_plan(pack, stakeholder, language="en"):
    if stakeholder not in AUDIENCES:
        raise ValueError("Unsupported stakeholder")
    if language != "en":
        raise ValueError("P0 county plans support English only")
    configured = os.getenv("GEMMA_PROVIDER", "disabled")
    status = "Gemma disabled; deterministic evidence rendering" if configured == "disabled" else "Configured Gemma provider is not verified in this county app; Gemma was NOT called"
    action, geo = ACTIONS[stakeholder], pack["geography"]
    lines = [f"# Development plan: {geo['name']}, Florida", f"Audience: {AUDIENCES[stakeholder]}", "", "**Generation mode: `template_fallback` — deterministic template, not Gemma output.**", status, "", f"Methodology: `{pack['methodology']['version']}`. {pack['methodology']['disclaimer']}", "", "## Evidence snapshot"]
    for item in pack["indicators"]:
        value = "N/A" if item["raw_value"] is None else f"{item['raw_value']:,.6g}"
        lines.append(f"- {item['label']}: {value} {item['unit']} ({item['year']}; [{item['source_id']}], field `{item['source_field']}`).")
    lines.extend(["", "## Derived prototype signals"])
    for key, item in pack["derived_scores"].items():
        value = "N/A" if item["value"] is None else f"{item['value']:.2f} / 100"
        lines.append(f"- {key.replace('_', ' ').title()}: {value}; {item['interpretation']}. {item['caveat']}")
    lines.extend(["", "## Priority challenges", action["priority"], "", "## Local assets and opportunities", "Use supplied farm, farmers-market and retailer observations as historical leads to verify, not current inventories or proof of feasibility.", "", "## Recommended interventions", action["actions"], "", "## Implementation phases", "- Discovery: validate vintages, interview residents and map current services and assets.", "- Co-design: assess alternatives, feasibility, operating ownership, accessibility and funding eligibility.", "- Pilot and review: run a bounded, consent-based pilot; publish monitoring results and adapt before expansion.", "", "## Partners / stakeholders to consult", action["partners"], "", "## Measurement KPIs", action["metrics"], "", "## Risks, assumptions and missing evidence", "Scores are relative to the Florida reference set. Historical vintages, modeled estimates and overlapping access/poverty inputs can bias the composite. No budget, promised impact, medical claim, causal effect or confirmed partnership is inferred."])
    lines.extend(f"- Missing: {gap}." for gap in pack["missing_data"])
    lines.extend(["", "## Source references and data vintages"])
    lines.extend(f"- [{s['source_id']}] {s['source_name']} — {s['data_vintage']}; {s['url']}" for s in pack["sources"])
    lines.extend(["", "Data mode: public-source fixture; not a live Snowflake session. Human review and updated local evidence are required before public release or investment."])
    return PlanResult("\n".join(lines), provider_status=status)
