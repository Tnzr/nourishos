# NourishOS Roadmaps

- [`hackathon-plan.yaml`](hackathon-plan.yaml) — frozen hackathon execution plan retained for submission context.
- [`nourishos-agentic-roadmap.yaml`](nourishos-agentic-roadmap.yaml) — canonical post-hackathon smart agentic roadmap. Edit this file first when roadmap state changes.
- [`nourishos-agentic-roadmap.generated.md`](nourishos-agentic-roadmap.generated.md) — generated Mermaid/table projection of the canonical roadmap. Do not edit directly.
- [`../docs/development-plan/nourishos-smart-agentic-roadmap.md`](../docs/development-plan/nourishos-smart-agentic-roadmap.md) — operator-facing narrative covering technical, venture, social-initiative and agentic-marketing tracks.

Validate and regenerate the projection with:

```bash
python3 scripts/render_agentic_roadmap.py
```

Scaffold percent means implementation evidence exists. Exit status means real-world validation status. They are intentionally separate.
