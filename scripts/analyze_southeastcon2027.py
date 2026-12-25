"""Reproducible sensitivity and provenance analysis for the SoutheastCon paper.

The analysis intentionally uses the production tract scoring implementation in
``scripts/score_indicators.py`` rather than a parallel scoring formula. It
recomputes the baseline from the raw public extract, verifies it against the
committed scored artifact, then perturbs composite weights and audits the
provenance/coverage chain.

Usage:
    python scripts/analyze_southeastcon2027.py
"""
import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib import util as import_util
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "analysis" / "southeastcon2027"
RAW_CSV = ROOT / "data" / "sample" / "florida_miami_dade_extract.csv"
SCORED_CSV = ROOT / "data" / "processed" / "tract_scores.csv"
GEOMETRY = ROOT / "data" / "sample" / "tract_geometry.geojson"
REGISTRY = ROOT / "data" / "sample" / "source_registry.json"
CONFIG = ROOT / "config" / "indicator_weights.yaml"

COMPONENTS = {
    "access_capacity": {
        "label": "Access",
        "score_column": "score_food_access_gap_score",
        "invert": True,
    },
    "affordability_security": {
        "label": "Affordability",
        "score_column": "score_affordability_need_score",
        "invert": True,
    },
    "health_environment": {
        "label": "Health",
        "score_column": "score_nutrition_health_burden_score",
        "invert": True,
    },
    "production_opportunity": {
        "label": "Production",
        "score_column": "score_production_opportunity_score",
        "invert": False,
    },
    "distribution_infrastructure": {
        "label": "Distribution",
        "score_column": "score_distribution_capacity_score",
        "invert": False,
    },
    "resilience_capacity": {
        "label": "Resilience",
        "score_column": "score_resilience_risk_score",
        "invert": True,
    },
}
EMPIRICAL_COMPONENTS = [
    "access_capacity",
    "affordability_security",
    "health_environment",
    "production_opportunity",
    "resilience_capacity",
]


def read_geometry():
    payload = json.loads(GEOMETRY.read_text(encoding="utf-8"))
    records = []
    for feature in payload["features"]:
        records.append({
            "geography_id": str(feature["properties"]["geography_id"]),
            "geometry": shape(feature["geometry"]),
        })
    return gpd.GeoDataFrame(records, geometry="geometry", crs="EPSG:4326")


def load_scoring_module():
    path = ROOT / "scripts" / "score_indicators.py"
    spec = import_util.spec_from_file_location("nourishos_score_indicators", path)
    module = import_util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_raw_rows():
    scoring = load_scoring_module()
    with open(RAW_CSV, encoding="utf-8") as fh:
        rows = [dict(r) for r in csv.DictReader(fh)]
    numeric = [i[0] for i in scoring.INDICATORS] + [
        "hurricane_risk_score", "flood_risk_score", "heat_risk_score",
        "social_vulnerability_score", "community_resilience_score"]
    for row in rows:
        row["geography_id"] = str(row["geography_id"])
        for col in numeric:
            value = row.get(col)
            try:
                row[col] = float(value) if value not in (None, "") else None
            except (TypeError, ValueError):
                row[col] = None
    return rows, scoring


def recompute_baseline():
    rows, scoring = read_raw_rows()
    weights_cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    scored_rows = scoring.score_rows(rows, weights_cfg)
    recomputed = pd.DataFrame(scored_rows)
    return recomputed, scoring, weights_cfg


def validate_against_committed(recomputed, geometry_rows, expected_rows=706):
    committed = pd.read_csv(SCORED_CSV, dtype={"geography_id": str})
    merged = recomputed.merge(
        committed,
        on="geography_id",
        how="outer",
        suffixes=("_recomputed", "_committed"),
        indicator=True,
    )
    checks = {
        "row_count_recomputed": int(len(recomputed)),
        "row_count_committed": int(len(committed)),
        "geoid_merge": str(merged["_merge"].value_counts().to_dict()),
    }
    score_cols = [spec["score_column"] for spec in COMPONENTS.values() if spec["score_column"] != "score_distribution_capacity_score"]
    score_cols += ["score_food_sovereignty_score", "score_intervention_priority_score"]
    max_diffs = {}
    coverage_mismatches = {}
    for col in score_cols:
        a = pd.to_numeric(merged[f"{col}_recomputed"], errors="coerce")
        b = pd.to_numeric(merged[f"{col}_committed"], errors="coerce")
        coverage_mismatches[col] = int((a.notna() != b.notna()).sum())
        diff = (a - b).abs().max()
        max_diffs[col] = None if pd.isna(diff) else float(diff)
    checks["max_abs_score_difference"] = max_diffs
    checks["coverage_mismatches"] = coverage_mismatches
    checks["geoid_unique"] = bool(recomputed["geography_id"].astype(str).is_unique)
    checks["all_miami_dade"] = bool((recomputed["county_fips"].astype(int) == 12086).all())
    checks["geometry_rows"] = int(geometry_rows)
    checks["passed"] = (
        len(recomputed) == len(committed) == expected_rows == geometry_rows
        and merged["_merge"].eq("both").all()
        and checks["geoid_unique"]
        and checks["all_miami_dade"]
        and all((d is None or d <= 1e-9) for d in max_diffs.values())
        and not any(coverage_mismatches.values())
    )
    return checks


def capacity_frame(baseline):
    out = pd.DataFrame({"geography_id": baseline["geography_id"].astype(str)})
    for component, spec in COMPONENTS.items():
        col = spec["score_column"]
        if col in baseline:
            values = pd.to_numeric(baseline[col], errors="coerce")
            out[component] = 100.0 - values if spec["invert"] else values
        else:
            out[component] = np.nan
    return out


def composite_from_capacity(capacity, weights):
    cols = list(COMPONENTS)
    caps = capacity[cols].to_numpy(dtype=float)
    w = np.array([weights.get(c, 0.0) for c in cols], dtype=float)
    valid = np.isfinite(caps) & (w > 0)
    weighted = np.where(valid, caps * w, 0.0)
    denom = (valid * w).sum(axis=1)
    values = weighted.sum(axis=1) / np.where(denom == 0, np.nan, denom)
    series = pd.Series(values, index=capacity.index)
    # Production publishes one-decimal scores; sensitivity ranks must use that deployed resolution.
    return series.map(lambda v: round(float(v), 1) if np.isfinite(v) else np.nan)


def ranks_desc(values):
    arr = np.asarray(values, dtype=float)
    return pd.Series(-arr).rank(method="average", na_option="keep").to_numpy(dtype=float)


def topk_set(values, k, tie_keys):
    arr = np.asarray(values, dtype=float)
    keys = np.asarray(tie_keys).astype(str)
    order = sorted(range(len(arr)), key=lambda i: (-arr[i], keys[i]))
    return {keys[i] for i in order[:k]}


def scenario_definitions(base_weights):
    scenarios = {
        "baseline": dict(base_weights),
        "equal_available": {k: (0.2 if k in EMPIRICAL_COMPONENTS else 0.0) for k in COMPONENTS},
    }
    for component in EMPIRICAL_COMPONENTS:
        for direction, multiplier in [("low", 0.5), ("high", 1.5)]:
            weights = dict(base_weights)
            weights[component] *= multiplier
            scenarios[f"{component}_{direction}"] = weights
    return scenarios


def compare_to_baseline(baseline_scores, scores, k, tie_keys):
    valid = np.isfinite(np.asarray(baseline_scores, dtype=float)) & np.isfinite(np.asarray(scores, dtype=float))
    if valid.sum() < 3:
        return dict(spearman_rho=np.nan, mean_abs_rank_change=np.nan, max_abs_rank_change=np.nan, top_decile_overlap=np.nan)
    b = np.asarray(baseline_scores)[valid]
    s = np.asarray(scores)[valid]
    keys = np.asarray(tie_keys).astype(str)[valid]
    br = ranks_desc(b)
    sr = ranks_desc(s)
    rho = float(np.corrcoef(br, sr)[0, 1])
    top_overlap = len(topk_set(b, k, keys) & topk_set(s, k, keys)) / k
    return {
        "spearman_rho": rho,
        "mean_abs_rank_change": float(np.mean(np.abs(br - sr))),
        "max_abs_rank_change": float(np.max(np.abs(br - sr))),
        "top_decile_overlap": float(top_overlap),
    }


def effective_weight_summary(capacity, base_weights):
    rows = []
    cols = list(COMPONENTS)
    caps = capacity[cols].to_numpy(dtype=float)
    base = np.array([base_weights.get(c, 0.0) for c in cols], dtype=float)
    valid = np.isfinite(caps) & (base > 0)
    denom = (valid * base).sum(axis=1)
    for j, component in enumerate(cols):
        eff = np.where(valid[:, j], base[j] / np.where(denom == 0, np.nan, denom), 0.0)
        rows.append({
            "component": component,
            "label": COMPONENTS[component]["label"],
            "nominal_weight": float(base_weights.get(component, 0.0)),
            "mean_effective_weight": float(np.mean(eff)),
            "tracts_present": int(np.isfinite(caps[:, j]).sum()),
        })
    return pd.DataFrame(rows)


def provenance_table(baseline, scoring):
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    registry_by_id = {x.get("source_id"): x for x in registry if x.get("source_id")}
    indicator_rows = []
    for item in scoring.INDICATORS:
        (field, label, unit, year, source_id, direction, confidence, is_estimate) = item
        values = pd.to_numeric(baseline.get(field), errors="coerce") if field in baseline else pd.Series(dtype=float)
        used_by = [score_id for score_id, spec in scoring.DERIVED.items() if field in spec["inputs"]]
        src = registry_by_id.get(source_id, {})
        count = int(values.notna().sum()) if len(values) else 0
        indicator_rows.append({
            "field": field,
            "label": label,
            "unit": unit,
            "year": year,
            "source_id": source_id,
            "publisher": src.get("publisher", ""),
            "source_vintage": src.get("data_vintage", ""),
            "geography_level": src.get("geography_level", ""),
            "direction": direction,
            "confidence": confidence,
            "is_estimate": bool(is_estimate),
            "used_by": ";".join(used_by) or "context/not used in derived scores",
            "covered_tracts": count,
            "coverage_pct": round(100.0 * count / len(baseline), 2),
            "source_url": src.get("url", ""),
            "source_notes": src.get("notes", ""),
        })
    return pd.DataFrame(indicator_rows), registry


def make_provenance_report(indicators, registry, validation_checks, summary, outdir):
    lines = []
    lines.append("# NourishOS SoutheastCon 2027 provenance and coverage audit")
    lines.append("")
    lines.append(f"Generated: {datetime.now(timezone.utc).isoformat()}")
    lines.append("")
    lines.append("## Chain-of-custody checks")
    lines.append("")
    lines.append(f"- Recomputed tract rows: {validation_checks['row_count_recomputed']}; committed scored rows: {validation_checks['row_count_committed']}.")
    lines.append(f"- GEOID merge result: `{validation_checks['geoid_merge']}`.")
    worst = max((v or 0) for v in validation_checks["max_abs_score_difference"].values())
    lines.append(f"- Maximum absolute difference between recomputed and committed scores: {worst:.3f} points; validation passed: `{validation_checks['passed']}`.")
    lines.append(f"- Input extract SHA-256: `{sha256(RAW_CSV)}`.")
    lines.append(f"- Scoring configuration SHA-256: `{sha256(CONFIG)}`.")
    lines.append(f"- Production scoring script SHA-256: `{sha256(ROOT / 'scripts' / 'score_indicators.py')}`.")
    lines.append("")
    lines.append("## Input coverage")
    lines.append("")
    lines.append("| Field | Source | Vintage | Coverage | Used by | Estimate? |")
    lines.append("|---|---:|---:|---:|---|---:|")
    for row in indicators.itertuples(index=False):
        lines.append(
            f"| `{row.field}` | {row.publisher} | {row.source_vintage or row.year} | "
            f"{row.covered_tracts}/706 ({row.coverage_pct:.1f}%) | {row.used_by} | {row.is_estimate} |"
        )
    lines.append("")
    lines.append("## Provenance observations")
    lines.append("")
    zero = indicators[indicators["covered_tracts"] == 0]["field"].tolist()
    if zero:
        lines.append("- Completely missing inputs: " + ", ".join(f"`{x}`" for x in zero) + ". They remain null in the scoring chain and reduce the input set used by access and affordability subscores.")
    lines.append("- `distribution_infrastructure` has a configured 10% nominal weight but no tract-level distribution-capacity input in this extract. The implementation re-normalizes over available components, so the nominal weight has no empirical effect here.")
    lines.append("- The source registry does not carry per-file SHA-256 hashes for the tract extract inputs; this analysis adds hashes for the exact files used, but upstream raw-file hash capture remains a remediation item.")
    lines.append("- `census_acs_2023` is a legacy source identifier: its registry vintage is 2020--2024 because the key-free Census Reporter mirror resolves to the 2024 ACS 5-year release.")
    cdc_note = next((x.get("notes", "") for x in registry if x.get("source_id") == "cdc_places_2025"), "")
    if "food insecurity" in cdc_note.lower() and "food_insecurity_social_need_rate" in zero:
        lines.append("- The CDC registry note says food-insecurity and SNAP social-need measures are included, but both fields are empty in the merged tract extract. This inconsistency is surfaced rather than silently corrected.")
    lines.append("")
    lines.append("## Sensitivity summary")
    lines.append("")
    for key, value in summary.items():
        lines.append(f"- `{key}`: {value}")
    report = "\n".join(lines) + "\n"
    (outdir / "provenance_report.md").write_text(report, encoding="utf-8")
    return report


def plot_sensitivity_tornado(scenarios, figdir):
    rows = []
    for component in EMPIRICAL_COMPONENTS:
        subset = scenarios[scenarios["changed_component"] == component]
        if subset.empty:
            continue
        rows.append({
            "component": COMPONENTS[component]["label"],
            "mean_abs_rank_change": subset["mean_abs_rank_change"].max(),
            "min_spearman": subset["spearman_rho"].min(),
            "min_top_overlap": subset["top_decile_overlap"].min(),
        })
    df = pd.DataFrame(rows).sort_values("mean_abs_rank_change")
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    colors = plt.cm.viridis(np.linspace(0.2, 0.78, len(df)))
    ax.barh(df["component"], df["mean_abs_rank_change"], color=colors)
    ax.set_xlabel("Mean absolute tract-rank change under ±50% weight perturbation")
    ax.set_ylabel("")
    ax.grid(axis="x", alpha=0.25)
    for idx, value in enumerate(df["mean_abs_rank_change"]):
        ax.text(value + 0.25, idx, f"{value:.1f}", va="center", fontsize=8)
    ax.set_xlim(0, max(df["mean_abs_rank_change"]) * 1.18)
    fig.tight_layout()
    fig.savefig(figdir / "fig_weight_sensitivity.png", dpi=300)
    fig.savefig(figdir / "fig_weight_sensitivity.pdf")
    plt.close(fig)
    return df


# Figure viewport only; validation and sensitivity scoring still use all 706 tracts.
MAP_DISPLAY_BOUNDS = {
    "west": -80.40,
    "south": 25.50,
    "east": -80.11,
    "north": 25.98,
}


def plot_maps(stability, figdir):
    geoms = read_geometry()
    geoms["geography_id"] = geoms["geography_id"].astype(str)
    merged = geoms.merge(stability, on="geography_id", how="left")
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.5))
    plot_args = {"edgecolor": "#222222", "linewidth": 0.08, "missing_kwds": {"color": "#444444", "alpha": 0.45}}
    merged.plot(column="baseline_food_sovereignty_score", ax=axes[0], cmap="viridis", legend=True,
                legend_kwds={"shrink": 0.62, "label": "FSS (0–100)"}, **plot_args)
    axes[0].set_title("Baseline Food Sovereignty Score", fontsize=10)
    merged.plot(column="mc_rank_p10_p90_width", ax=axes[1], cmap="magma", legend=True,
                legend_kwds={"shrink": 0.62, "label": "P10–P90 rank width"}, **plot_args)
    axes[1].set_title("Monte Carlo rank instability", fontsize=10)
    for ax in axes:
        ax.set_xlim(MAP_DISPLAY_BOUNDS["west"], MAP_DISPLAY_BOUNDS["east"])
        ax.set_ylim(MAP_DISPLAY_BOUNDS["south"], MAP_DISPLAY_BOUNDS["north"])
        ax.set_axis_off()
        ax.set_aspect("equal")
    fig.tight_layout(pad=0.4)
    fig.savefig(figdir / "fig_map_score_stability.png", dpi=300)
    fig.savefig(figdir / "fig_map_score_stability.pdf")
    plt.close(fig)


def plot_coverage(indicators, figdir):
    plot_df = indicators.sort_values("coverage_pct", ascending=True).copy()
    publishers = sorted(plot_df["publisher"].unique())
    palette = dict(zip(publishers, plt.cm.Set2(np.linspace(0, 1, len(publishers)))))
    colors = [palette[p] for p in plot_df["publisher"]]
    fig, ax = plt.subplots(figsize=(7.0, 5.2))
    ax.barh(plot_df["field"], plot_df["coverage_pct"], color=colors)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Tract coverage (%)")
    ax.tick_params(axis="y", labelsize=7)
    ax.grid(axis="x", alpha=0.25)
    handles = [plt.Rectangle((0, 0), 1, 1, color=palette[p]) for p in publishers]
    ax.legend(handles, publishers, loc="lower right", fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(figdir / "fig_provenance_coverage.png", dpi=300)
    fig.savefig(figdir / "fig_provenance_coverage.pdf")
    plt.close(fig)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run(outdir=DEFAULT_OUT, iterations=1000):
    outdir = Path(outdir)
    figdir = outdir / "figures"
    outdir.mkdir(parents=True, exist_ok=True)
    figdir.mkdir(parents=True, exist_ok=True)

    baseline, scoring, weights_cfg = recompute_baseline()
    geometry_rows = len(read_geometry())
    validation_checks = validate_against_committed(baseline, geometry_rows)
    capacity = capacity_frame(baseline)
    base_weights = weights_cfg["food_sovereignty_score"]

    # The Monte Carlo implementation is parameterized for tests; production output uses 1000.
    scenarios, scenario_scores, stability, sensitivity_summary, mc_iterations = run_weight_sensitivity_limited(
        capacity, base_weights, iterations
    )
    effective = effective_weight_summary(capacity, base_weights)
    indicators, registry = provenance_table(baseline, scoring)

    numeric_scores = baseline[[
        "score_food_access_gap_score", "score_affordability_need_score",
        "score_nutrition_health_burden_score", "score_production_opportunity_score",
        "score_resilience_risk_score", "score_food_sovereignty_score",
        "score_intervention_priority_score"
    ]].apply(pd.to_numeric, errors="coerce")
    describe = numeric_scores.describe().T.reset_index().rename(columns={"index": "score"})
    corr = numeric_scores.corr(method="spearman", min_periods=100).reset_index().rename(columns={"index": "score"})

    tornado = plot_sensitivity_tornado(scenarios, figdir)
    plot_maps(stability, figdir)
    plot_coverage(indicators, figdir)

    scenarios.to_csv(outdir / "deterministic_weight_scenarios.csv", index=False)
    scenario_scores.to_csv(outdir / "scenario_food_sovereignty_scores.csv", index=False)
    stability.to_csv(outdir / "tract_rank_stability.csv", index=False)
    effective.to_csv(outdir / "effective_weights.csv", index=False)
    indicators.to_csv(outdir / "input_provenance_coverage.csv", index=False)
    describe.to_csv(outdir / "score_descriptive_statistics.csv", index=False)
    corr.to_csv(outdir / "score_spearman_correlations.csv", index=False)
    tornado.to_csv(outdir / "weight_sensitivity_tornado.csv", index=False)
    mc_iterations.to_csv(outdir / "monte_carlo_iteration_metrics.csv", index=False)

    analysis_summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "methodology_version": weights_cfg.get("methodology_version"),
        "validation": validation_checks,
        "sensitivity": sensitivity_summary,
        "map_display_bounds": MAP_DISPLAY_BOUNDS,
        "score_summary": {
            col: {
                "coverage": int(numeric_scores[col].notna().sum()),
                "mean": float(numeric_scores[col].mean()),
                "std": float(numeric_scores[col].std()),
                "min": float(numeric_scores[col].min()),
                "max": float(numeric_scores[col].max()),
            }
            for col in numeric_scores.columns
        },
        "completeness": {
            "mean": float(pd.to_numeric(baseline["data_completeness_score"], errors="coerce").mean()),
            "median": float(pd.to_numeric(baseline["data_completeness_score"], errors="coerce").median()),
            "min": float(pd.to_numeric(baseline["data_completeness_score"], errors="coerce").min()),
            "max": float(pd.to_numeric(baseline["data_completeness_score"], errors="coerce").max()),
        },
        "lila_tracts": int(pd.to_numeric(baseline["low_income_low_access_flag"], errors="coerce").sum()),
        "inputs": {
            "raw_extract_sha256": sha256(RAW_CSV),
            "scored_extract_sha256": sha256(SCORED_CSV),
            "geometry_sha256": sha256(GEOMETRY),
            "source_registry_sha256": sha256(REGISTRY),
            "weights_sha256": sha256(CONFIG),
            "scoring_script_sha256": sha256(ROOT / "scripts" / "score_indicators.py"),
            "analysis_script_sha256": sha256(ROOT / "scripts" / "analyze_southeastcon2027.py"),
        },
        "software": {
            "python": platform.python_version(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "geopandas": gpd.__version__,
        },
    }
    try:
        analysis_summary["git_revision"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        analysis_summary["git_revision"] = None

    write_json(outdir / "analysis_summary.json", analysis_summary)
    make_provenance_report(indicators, registry, validation_checks, sensitivity_summary, outdir)

    manifest = dict(analysis_summary)
    manifest["outputs"] = sorted(p.name for p in outdir.iterdir() if p.is_file()) + [
        f"figures/{p.name}" for p in figdir.iterdir() if p.is_file()]
    write_json(outdir / "run_manifest.json", manifest)
    return analysis_summary


def run_weight_sensitivity_limited(capacity, base_weights, iterations):
    n = len(capacity)
    k = int(np.ceil(n * 0.10))
    baseline_scores = composite_from_capacity(capacity, base_weights).to_numpy()
    scenarios = scenario_definitions(base_weights)
    scenario_rows = []
    scenario_score_frame = pd.DataFrame({"geography_id": capacity["geography_id"]})
    for name, weights in scenarios.items():
        scores = composite_from_capacity(capacity, weights).to_numpy()
        scenario_score_frame[name] = scores
        metrics = compare_to_baseline(baseline_scores, scores, k, capacity["geography_id"])
        changed = {c: weights[c] for c in EMPIRICAL_COMPONENTS if not np.isclose(weights[c], base_weights[c])}
        if len(changed) == 1:
            changed_component = next(iter(changed))
            multiplier = changed[changed_component] / base_weights[changed_component]
        else:
            changed_component = "" if not changed else "multiple"
            multiplier = 1.0
        scenario_rows.append({
            "scenario": name,
            "changed_component": changed_component,
            "multiplier": multiplier,
            **metrics,
        })

    rng = np.random.default_rng(20261225)
    multipliers = rng.uniform(0.5, 1.5, size=(iterations, len(EMPIRICAL_COMPONENTS)))
    ranks = np.empty((iterations, n), dtype=float)
    mc_metrics = []
    for idx, mult in enumerate(multipliers):
        weights = dict(base_weights)
        for component, multiplier in zip(EMPIRICAL_COMPONENTS, mult):
            weights[component] = base_weights[component] * float(multiplier)
        scores = composite_from_capacity(capacity, weights).to_numpy()
        ranks[idx] = ranks_desc(scores)
        mc_metrics.append(compare_to_baseline(baseline_scores, scores, k, capacity["geography_id"]))

    mc = pd.DataFrame(mc_metrics)
    baseline_ranks = ranks_desc(baseline_scores)
    stability = pd.DataFrame({
        "geography_id": capacity["geography_id"],
        "baseline_food_sovereignty_score": baseline_scores,
        "baseline_rank": baseline_ranks,
        "mc_rank_mean": ranks.mean(axis=0),
        "mc_rank_p10": np.percentile(ranks, 10, axis=0),
        "mc_rank_p90": np.percentile(ranks, 90, axis=0),
    })
    stability["mc_rank_iqr_width"] = np.percentile(ranks, 75, axis=0) - np.percentile(ranks, 25, axis=0)
    stability["mc_rank_p10_p90_width"] = stability["mc_rank_p90"] - stability["mc_rank_p10"]
    stability["mc_rank_min"] = ranks.min(axis=0)
    stability["mc_rank_max"] = ranks.max(axis=0)

    summary = {
        "iterations": int(iterations),
        "random_seed": 20261225,
        "tracts": int(n),
        "top_decile_size": int(k),
        "spearman_rho_mean": float(mc["spearman_rho"].mean()),
        "spearman_rho_p05": float(mc["spearman_rho"].quantile(0.05)),
        "spearman_rho_min": float(mc["spearman_rho"].min()),
        "mean_abs_rank_change_mean": float(mc["mean_abs_rank_change"].mean()),
        "mean_abs_rank_change_p95": float(mc["mean_abs_rank_change"].quantile(0.95)),
        "max_abs_rank_change_median": float(mc["max_abs_rank_change"].median()),
        "max_abs_rank_change_p95": float(mc["max_abs_rank_change"].quantile(0.95)),
        "top_decile_overlap_mean": float(mc["top_decile_overlap"].mean()),
        "top_decile_overlap_p05": float(mc["top_decile_overlap"].quantile(0.05)),
        "top_decile_overlap_min": float(mc["top_decile_overlap"].min()),
        "tracts_rank_p10_p90_width_gt_100": int((stability["mc_rank_p10_p90_width"] > 100).sum()),
        "tracts_rank_p10_p90_width_gt_200": int((stability["mc_rank_p10_p90_width"] > 200).sum()),
    }
    return pd.DataFrame(scenario_rows), scenario_score_frame, stability, summary, mc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--iterations", type=int, default=1000)
    args = parser.parse_args()
    summary = run(args.outdir, args.iterations)
    validation = summary["validation"]
    print(f"[analysis] wrote {args.outdir}")
    print(f"[analysis] validation passed={validation['passed']} tracts={validation['row_count_recomputed']}")
    sens = summary["sensitivity"]
    print(
        "[analysis] monte-carlo rho_mean={:.3f} top10_overlap_mean={:.3f} "
        "mean_abs_rank_change={:.1f}".format(
            sens["spearman_rho_mean"], sens["top_decile_overlap_mean"], sens["mean_abs_rank_change_mean"]
        )
    )
    if not validation["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
