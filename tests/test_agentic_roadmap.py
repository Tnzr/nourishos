import copy
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.render_agentic_roadmap import validate  # noqa: E402


def test_canonical_agentic_roadmap_validates_and_projects():
    result = subprocess.run(
        [sys.executable, "scripts/render_agentic_roadmap.py"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert "validated 25 nodes" in result.stdout
    assert (ROOT / "roadmap" / "nourishos-agentic-roadmap.generated.md").exists()


def test_agentic_roadmap_rejects_unknown_edge_target():
    doc = yaml.safe_load((ROOT / "roadmap" / "nourishos-agentic-roadmap.yaml").read_text())
    broken = copy.deepcopy(doc)
    broken["edges"].append({
        "source": "tech-roadmap-system",
        "target": "missing-node",
        "type": "depends_on",
        "label": "bad edge",
    })
    with pytest.raises(SystemExit):
        validate(broken)


def test_agentic_roadmap_has_required_integration_nodes():
    doc = yaml.safe_load((ROOT / "roadmap" / "nourishos-agentic-roadmap.yaml").read_text())
    ids = {node["id"] for node in doc["nodes"]}
    assert {
        "tech-google-forms",
        "tech-petition-workflow",
        "tech-qr-utm",
        "tech-generated-art",
        "tech-outreach-console",
        "venture-paid-pilot",
        "social-impact-measurement",
    } <= ids


def test_generated_evidence_links_resolve_from_projection():
    text = (ROOT / "roadmap" / "nourishos-agentic-roadmap.generated.md").read_text()
    assert "(../data/processed/tract_scores.csv)" in text
    assert "(../sql/001_create_schemas.sql)" in text


def test_agentic_roadmap_rejects_scalar_exit_criteria():
    doc = yaml.safe_load((ROOT / "roadmap" / "nourishos-agentic-roadmap.yaml").read_text())
    broken = copy.deepcopy(doc)
    broken["nodes"][0]["exit_criteria"] = "one plain-text criterion"
    with pytest.raises(SystemExit):
        validate(broken)
