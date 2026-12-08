#!/usr/bin/env python3
"""Validate and project the canonical NourishOS agentic roadmap YAML."""
from pathlib import Path
import sys
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "roadmap" / "nourishos-agentic-roadmap.yaml"
OUTPUT = ROOT / "roadmap" / "nourishos-agentic-roadmap.generated.md"

KINDS = {"phase", "submodule", "workstream", "decision", "artifact", "evidence", "gate"}
TRACKS = {"technical", "venture", "social_initiative", "agentic_marketing", "governance", "data"}
STATUSES = {"complete", "in_progress", "planned", "blocked"}
EXIT_STATUSES = {"validated", "in_progress", "not_started", "blocked"}
EDGE_TYPES = {"depends_on", "informs", "blocks", "produces", "validates", "supersedes"}
EVIDENCE_LABELS = {"Measured", "Estimated", "Projected", "Modeled"}
REQUIRED_NODE_KEYS = {
    "id", "kind", "track", "title", "status", "scaffold_pct", "exit_status",
    "owner", "horizon", "methodology", "evidence", "exit_criteria",
}


def fail(errors):
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    raise SystemExit(1)


def validate_errors(doc):
    errors = []
    for key in ["topic", "version", "canonical_source", "principles", "nodes", "edges", "readiness_gates", "activity_model"]:
        if key not in doc:
            errors.append(f"missing root key {key}")
    nodes = doc.get("nodes") or []
    edges = doc.get("edges") or []
    ids = set()
    for idx, node in enumerate(nodes):
        label = node.get("id", f"node[{idx}]")
        missing = REQUIRED_NODE_KEYS - set(node)
        if missing:
            errors.append(f"{label}: missing keys {sorted(missing)}")
        if node.get("id") in ids:
            errors.append(f"{label}: duplicate id")
        ids.add(node.get("id"))
        if node.get("kind") not in KINDS:
            errors.append(f"{label}: invalid kind {node.get('kind')}")
        if node.get("track") not in TRACKS:
            errors.append(f"{label}: invalid track {node.get('track')}")
        if node.get("status") not in STATUSES:
            errors.append(f"{label}: invalid status {node.get('status')}")
        if node.get("exit_status") not in EXIT_STATUSES:
            errors.append(f"{label}: invalid exit_status {node.get('exit_status')}")
        pct = node.get("scaffold_pct")
        if not isinstance(pct, int) or not 0 <= pct <= 100:
            errors.append(f"{label}: scaffold_pct must be integer 0..100")
        for field in ["evidence", "exit_criteria"]:
            if not isinstance(node.get(field), list):
                errors.append(f"{label}: {field} must be a list")
        if isinstance(node.get("evidence"), list):
            for ev in node["evidence"]:
                if ev.get("label") not in EVIDENCE_LABELS:
                    errors.append(f"{label}: invalid evidence label {ev.get('label')}")
    for gate in doc.get("readiness_gates") or []:
        if not isinstance(gate.get("required_evidence"), list):
            errors.append(f"gate {gate.get('id')}: required_evidence must be a list")
    for edge in edges:
        if edge.get("source") not in ids:
            errors.append(f"edge has unknown source {edge.get('source')}")
        if edge.get("target") not in ids:
            errors.append(f"edge has unknown target {edge.get('target')}")
        if edge.get("type") not in EDGE_TYPES:
            errors.append(f"edge {edge.get('source')}->{edge.get('target')}: invalid type {edge.get('type')}")
    return errors


def validate(doc):
    errors = validate_errors(doc)
    if errors:
        fail(errors)
    return doc


def esc(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def mermaid_id(node_id):
    return "n_" + "".join(ch if ch.isalnum() else "_" for ch in node_id)


def as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def projection_url(url):
    if not url or urlparse(url).scheme or url.startswith(("#", "../", "./")):
        return url
    return "../" + url


def render(doc):
    nodes = doc["nodes"]
    by_id = {node["id"]: node for node in nodes}
    lines = [
        f"# {doc['topic']} — Generated Graph Projection",
        "",
        "This file is generated from `roadmap/nourishos-agentic-roadmap.yaml` by `scripts/render_agentic_roadmap.py`. Edit the YAML, not this projection.",
        "",
        "## Dependency flow",
        "",
        "```mermaid",
        "flowchart LR",
    ]
    for node in nodes:
        label = f"{node['title']}\\n{node['status']} · scaffold {node['scaffold_pct']}% · exit {node['exit_status']}"
        lines.append(f"  {mermaid_id(node['id'])}[\"{label}\"]")
    for edge in doc["edges"]:
        label = edge.get("label") or edge["type"]
        lines.append(f"  {mermaid_id(edge['source'])} -- {label} --> {mermaid_id(edge['target'])}")
    lines.extend(["```", "", "## Nodes by track", ""])
    for track in sorted(TRACKS):
        track_nodes = [n for n in nodes if n["track"] == track]
        if not track_nodes:
            continue
        lines.extend([
            f"### {track.replace('_', ' ').title()}",
            "",
            "| Node | Kind | Status | Scaffold | Exit status | Horizon | Owner | Methodology |",
            "|---|---|---:|---:|---:|---|---|---|",
        ])
        for node in track_nodes:
            lines.append(
                f"| {esc(node['title'])} (`{node['id']}`) | {node['kind']} | {node['status']} | {node['scaffold_pct']}% | "
                f"{node['exit_status']} | {esc(node['horizon'])} | {esc(node['owner'])} | {esc(node['methodology'])} |"
            )
        lines.append("")
    lines.extend(["## Evidence", ""])
    for node in nodes:
        lines.append(f"### {node['title']}")
        lines.append("")
        for ev in as_list(node.get("evidence")):
            url = projection_url(ev.get("url"))
            link = f" ([evidence]({url}))" if url else ""
            lines.append(f"- **{ev['label']}:** {ev['text']}{link}")
        for item in as_list(node.get("exit_criteria")):
            lines.append(f"- Exit: {item}")
        lines.append("")
    lines.extend(["## Readiness gates", "", "| Gate | Status | Required evidence |", "|---|---|---|"])
    for gate in doc.get("readiness_gates") or []:
        evidence = "<br>".join(esc(x) for x in as_list(gate.get("required_evidence")))
        lines.append(f"| {esc(gate.get('id'))} | {esc(gate.get('status'))} | {evidence} |")
    lines.extend(["", "## Activity model", "", "```yaml", yaml.safe_dump(doc.get("activity_model"), sort_keys=False).strip(), "```", ""])
    return "\n".join(lines)


def main():
    doc = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
    validate(doc)
    OUTPUT.write_text(render(doc), encoding="utf-8")
    print(f"validated {len(doc['nodes'])} nodes, {len(doc['edges'])} edges")
    print(OUTPUT)


if __name__ == "__main__":
    main()
