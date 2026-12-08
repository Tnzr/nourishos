# NourishOS Roadmaps

- [`hackathon-plan.yaml`](hackathon-plan.yaml) — frozen hackathon execution plan retained for submission context.
- [`nourishos-agentic-roadmap.yaml`](nourishos-agentic-roadmap.yaml) — canonical post-hackathon smart agentic roadmap structure. Edit this file first when nodes, edges, gates, methodology or evidence change.
- [`nourishos-agentic-roadmap.generated.md`](nourishos-agentic-roadmap.generated.md) — generated Mermaid/table projection of the canonical roadmap. Do not edit directly.
- [`../docs/development-plan/nourishos-smart-agentic-roadmap.md`](../docs/development-plan/nourishos-smart-agentic-roadmap.md) — operator-facing narrative covering technical, venture, social-initiative and agentic-marketing tracks.
- [`../docs/specs/smart-roadmap-operations.md`](../docs/specs/smart-roadmap-operations.md) — operations guide for the interactive live roadmap API/UI, activity overlay, Sentinel, readiness gates and review boundaries.

The interactive app view is available at `/?view=roadmap` when the FastAPI backend serves the built frontend. Runtime operational activity is append-only and overlaid at read time; it does not replace structural edits to the canonical YAML. In this prototype the activity stream uses `data/runtime/roadmap-activity.jsonl` as a clearly labeled development fallback, not a production system of record.

Validate and regenerate the projection with:

```bash
python3 scripts/render_agentic_roadmap.py
```

Scaffold percent means implementation evidence exists. Exit status means real-world validation status. They are intentionally separate.
