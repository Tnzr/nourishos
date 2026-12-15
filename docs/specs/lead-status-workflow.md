# Lead qualification status workflow

The economic-development leads list is a screening heuristic, not a CRM. The status workflow adds durable operational state so operators can coordinate what happens after a tract is ranked.

## Statuses

Supported statuses:

- `new` — identified by the screening heuristic, no operator review yet
- `researching` — evidence, site constraints, partners or community context being checked
- `qualified` — evidence and partner pathway are strong enough for outreach preparation
- `contacted` — a human reports that contact occurred; NourishOS did not send it automatically
- `partner_engaged` — a human reports meaningful partner engagement
- `rejected` — operator determined the lead is not currently viable

Status labels are workflow state only. They never send outreach, prove that contact happened, prove partner engagement or represent funding commitments.

## API contract

`GET /api/leads/status` returns `nourishos.lead_status.v1` with:

- current latest status event by GEOID
- counts by status
- newest-first bounded event history
- persistence metadata and errors

`POST /api/leads/{geoid}/status` accepts:

```json
{
  "status": "qualified",
  "actor": "operator name or role",
  "notes": "evidence or coordination note"
}
```

Every change is append-only. The latest event for a GEOID is the current workflow status; prior events remain available for audit-oriented review.

## Authentication and rate limits

The workflow reuses `ROADMAP_OPERATOR_TOKEN` as the prototype operator credential. When the token is configured, or when database-backed persistence is configured, status reads and writes require `Authorization: Bearer <token>`. Database-backed deployments must configure the token; otherwise protected operations fail closed with 403. Missing/invalid authentication attempts and writes are rate-limited.

In a local demo with no token and no database URL, status operations remain available for evaluation. Do not treat that as production authentication.

## Persistence

`LEAD_STATUS_DATABASE_URL` enables the shared SQL operational store. Supported forms:

- `sqlite:///data/runtime/lead-status-events.db` for isolated development/tests
- PostgreSQL URLs for deployment

Without a database URL, `LEAD_STATUS_PATH` controls an owner-only (`0600`) JSONL development fallback. Unsupported schemes and write errors fail closed rather than silently falling back.

## Remaining production boundaries

Not yet implemented:

- CRM synchronization or webhook export
- per-user identity, roles, assignment and permission scopes
- contact outcome verification or deliverability integration
- notes editing/deletion and retention workflow
- automatic migration of legacy browser-local statuses
- cross-system audit separation
