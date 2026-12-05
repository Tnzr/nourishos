"""NourishOS — Food Sovereignty Intelligence Platform (hackathon MVP).

Streamlit map-first dashboard. Run:  streamlit run app/main.py
Mode labeling is truthful: demo mode reads the bundled real-data extract and
is never presented as a live Snowflake session; plan output from the
deterministic renderer is labeled template_fallback, not Gemma output.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import pydeck as pdk
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.services.ai_planner import get_planner  # noqa: E402
from app.services.data_provider import get_provider  # noqa: E402
from app.services.evidence_pack import build_evidence_pack  # noqa: E402

METHODOLOGY_VERSION = "prototype.v0.1"

LAYER_DEFS = [
    ("food_access_gap_score", "Food Access Gap Index", "higher = worse access", "need", "food_access_gap_score"),
    ("nutrition_health_burden_score", "Nutrition-Health Burden", "higher = greater burden", "need", "nutrition_health_burden_score"),
    ("production_opportunity_score", "Production Opportunity Index", "higher = stronger opportunity", "capacity", "production_opportunity_score"),
    ("resilience_risk_score", "Resilience Risk Index", "higher = greater risk", "need", "resilience_risk_score"),
    ("affordability_need_score", "Affordability & Need Index", "higher = greater need", "need", "affordability_need_score"),
    ("food_sovereignty_score", "Food Sovereignty Score", "higher = stronger capacity (prototype)", "capacity", "food_sovereignty_score"),
    ("intervention_priority_score", "Intervention Priority Score", "higher = higher priority (prototype)", "need", "intervention_priority_score"),
]


def score_color(v, direction):
    """Neutral sequential palette; no moral framing. Null = gray."""
    if v is None:
        return [140, 140, 140, 160]
    t = max(0.0, min(1.0, v / 100.0))
    if direction == "capacity":
        t = 1.0 - t
    return [int(60 + 180 * t), 90, int(220 - 150 * t), 200]


def main():
    st.set_page_config(page_title="NourishOS", page_icon="🌿", layout="wide")
    provider = get_provider()

    st.sidebar.title("🌿 NourishOS")
    st.sidebar.caption("Food Sovereignty Intelligence Platform")
    mode_chip = ("🟢 LIVE SNOWFLAKE" if provider.mode == "live_snowflake" else "🟡 DEMO MODE")
    st.sidebar.markdown(f"**{mode_chip}** — {provider.mode_label}")
    st.sidebar.markdown(f"Methodology: `{METHODOLOGY_VERSION}` (prototype, not validated)")
    st.sidebar.markdown(f"Data completeness shown per tract; missing values render **N/A**, never zero.")

    geographies = provider.list_geographies()
    scores = pd.DataFrame(provider.scores)
    geojson = provider.scored_geometry()

    # --- Layer selection (at least four derived layers, per spec) ---
    active = st.sidebar.multiselect(
        "Derived layers (base map shows the first selected)",
        [l[1] for l in LAYER_DEFS],
        default=[l[1] for l in LAYER_DEFS[:4]],
    )
    show_original = st.sidebar.checkbox("Show original indicators beside derived scores", value=True)
    st.sidebar.markdown("### Original data sources")
    for s in provider.source_registry():
        if s.get("source_id"):
            st.sidebar.markdown(f"**{s.get('source_name', s['source_id'])}** — {s.get('publisher','')} ({s.get('data_vintage','')})")

    name_by_layer = {l[1]: l for l in LAYER_DEFS}
    base_layer = name_by_layer.get(active[0]) if active else LAYER_DEFS[0]
    base_col = base_layer[0]
    direction = base_layer[3]

    for f in geojson.get("features", []):
        sc = f["properties"].get("scores", {})
        v = sc.get(base_col) if sc.get(base_col) is not None else sc.get(f"score_{base_col}")
        f["properties"]["color"] = score_color(v, direction)
        f["properties"]["value"] = v
        f["properties"]["label"] = f"{base_layer[1]}: {v if v is not None else 'N/A'}"

    st.title("Miami-Dade Food Sovereignty Map")
    st.caption(f"Layer: **{base_layer[1]}** — {base_layer[2]} · tract-level percentile (0–100) · gray = missing data")

    deck = pdk.Deck(
        map_style="mapbox://styles/mapbox/light-v9",
        initial_view_state=pdk.ViewState(
            latitude=25.72, longitude=-80.42, zoom=10, pitch=0),
        layers=[
            pdk.Layer(
                "GeoJsonLayer",
                data=geojson,
                get_fill_color="properties.color",
                get_line_color=[255, 255, 255, 120],
                line_width_min_pixels=1,
                pickable=True,
                auto_highlight=True,
            )
        ],
        tooltip={"text": "{label}"},
    )
    event = st.pydeck_chart(deck, use_container_width=True, selection_mode="single_select", on_select="rerun")

    # --- Geography selection: map click or selectbox ---
    sel_ids = [f["properties"]["geography_id"] for f in (event.selection or {}).get("features", [])]
    options = {g["geography_id"]: (g.get("name") or g["geography_id"]) for g in geographies}
    picked = st.selectbox(
        "Select a geography (or click a tract on the map)",
        ["—"] + list(options),
        format_func=lambda g: options.get(g, g),
        index=(list(options).index(sel_ids[0]) + 1) if sel_ids and sel_ids[0] in options else 0,
    )

    if picked and picked != "—":
        row = provider.get_geography(picked)
        if row is not None:
            registry = provider.source_registry()
            pack = build_evidence_pack(row, registry)
            render_detail(row, pack, show_original)
            render_plan_workflow(pack)
        else:
            st.info("No scored data for that tract.")


def render_detail(row, pack, show_original):
    st.subheader(f"Geography detail — {row.get('name') or row['geography_id']}")
    st.caption(f"GEOID `{row['geography_id']}` (string, preserved) · completeness {row.get('data_completeness_score')}% · methodology {pack['methodology']['version']}")

    ds = pack["derived_scores"]
    cols = st.columns(4)
    order = ["food_access_gap_score", "nutrition_health_burden_score",
             "production_opportunity_score", "resilience_risk_score"]
    for c, key in zip(cols, order):
        v = ds[key]["value"]
        c.metric(key.replace("_", " ").title(), v if v != "N/A" else "N/A",
                 help=ds[key]["interpretation"])
    cols2 = st.columns(4)
    for c, key in zip(cols2, ["affordability_need_score", "food_sovereignty_score",
                              "intervention_priority_score", "data_completeness_score"]):
        v = ds[key]["value"] if key in ds else pack.get("data_completeness_score")
        c.metric(key.replace("_", " ").title(), v if v is not None else "N/A",
                 help=ds.get(key, {}).get("interpretation", "share of expected indicators present"))

    if show_original:
        st.markdown("#### Original indicators beside normalized scores")
        df = pd.DataFrame(pack["indicators"])
        if not df.empty:
            df = df.rename(columns={"raw_value": "Original value", "normalized_value": "Normalized (0-100)"})
            st.dataframe(
                df[["label", "Original value", "unit", "Normalized (0-100)", "year", "source_id", "confidence"]],
                use_container_width=True, hide_index=True)
        if pack["missing_data"]:
            st.warning("Missing data (shown as N/A, never zero): " +
                       ", ".join(m["label"] for m in pack["missing_data"]))
        for cav in pack["caveats"]:
            st.caption(cav)


def render_plan_workflow(pack):
    st.markdown("#### Generate a development plan")
    stakeholder = st.selectbox("Stakeholder", list({"community_org": "Community organization / food council",
                                                    "city_county": "City/county planner",
                                                    "resident": "Resident / community member",
                                                    "state": "State / economic-development official"}))
    language = st.radio("Language", ["en", "es"], format_func={"en": "English", "es": "Español"}.get)
    focus = st.selectbox("Intervention focus", ["all", "access", "production", "distribution", "resilience", "economic development"])
    planner, status = get_planner()
    st.caption(f"Plan generator status: **{status}**")
    if st.button("Generate development plan"):
        text, meta = planner.generate(pack, stakeholder=stakeholder, language=language)
        if meta["provider"] != "gemma":
            st.info("Deterministic evidence renderer (`template_fallback`) — not Gemma output. "
                    "Every figure quoted from the evidence pack; set GEMMA_PROVIDER=huggingface + HF_TOKEN for Gemma generation.")
        st.markdown(text)
        st.download_button("Export plan (Markdown)", text,
                           file_name=f"nourishos_plan_{pack['geography']['id']}_{stakeholder}_{language}.md")
        with st.expander("Evidence pack JSON (what the planner received)"):
            st.json(json.dumps(pack, default=str)[:50000])


if __name__ == "__main__":
    main()
