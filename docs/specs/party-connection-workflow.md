# Party matching and connection workflow

Ranked leads become useful only when operators can coordinate the institutions needed to verify and implement a pilot. NourishOS therefore treats seeded parties as **candidate matches**, not verified partners, CRM contacts or endorsements.

## Matching model

Outreach packets include seeded candidate parties with:

- `fit_score` — transparent prototype score derived from the relevant need/opportunity dimension
- `match_reasons` — concise evidence-bound reasons for the match
- role, type and verification boundary
- `seeded_demo_record: true`

The current directory is intentionally small and demo-oriented. It must not be represented as a verified partner network. Operators can append an `operator_rationale` when local knowledge changes or corrects the generated match rationale.

## Connection actions

`POST /api/leads/{geoid}/party-connections/{party_id}` accepts:

```json
{
  "action": "approve_for_contact",
  "actor": "operator name or role",
  "notes": "verification or coordination note",
  "operator_rationale": "optional edited match rationale"
}
```

Supported actions:

- `update_rationale` — stores an operator-adjusted rationale without changing contact workflow status
- `approve_for_contact` — human approval that the party may be contacted manually
- `defer` — keep the candidate but postpone coordination
- `reject` — reject the candidate; notes are required
- `record_introduction` — self-reported operator note that an introduction happened outside NourishOS; notes are required

`GET /api/leads/{geoid}/party-connections` returns latest state by party, counts, bounded history, persistence metadata and errors. Rationale-update events do not revert an earlier contact approval; the latest rationale is attached to the latest workflow state independently.

## Authentication, persistence and boundaries

The workflow reuses `ROADMAP_OPERATOR_TOKEN` as the prototype operator credential. When configured, or when `PARTY_CONNECTION_DATABASE_URL` is configured, reads and writes require bearer authentication. Missing/invalid authentication attempts and writes are rate-limited.

`PARTY_CONNECTION_DATABASE_URL` enables the shared SQL operational store. Without it, `PARTY_CONNECTION_PATH` controls an owner-only (`0600`) JSONL development fallback. Unsupported schemes and write failures fail closed rather than silently falling back.

Actions never send email, make calls, synchronize a CRM, submit referrals or prove partner engagement. `record_introduction` is only an operator attestation about activity outside the system.

## Remaining production boundaries

Not yet implemented:

- verified party/contact directory with source provenance and refresh dates
- per-user identity, assignment, roles and party-specific permissions
- introduction outcome taxonomy feeding back into lead scoring
- contact deliverability or CRM synchronization
- editable party directory administration
- retention/deletion/export workflows
