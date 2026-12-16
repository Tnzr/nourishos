# Outreach approval console operations

NourishOS prepares outreach emails, petition drafts, flyers and packet copy, but approval state is operational workflow data — never authorization for an agent to send, publish or submit anything automatically.

## Scope implemented

The approval console is embedded in each generated outreach packet and aggregated into a cross-geography review queue. It records append-only review decisions for four artifact types:

- `packet`
- `email`
- `petition`
- `flyer`

Supported decisions are `approved`, `needs_changes` and `rejected`. `needs_changes` and `rejected` require operator notes so the next reviewer knows why the artifact is blocked. The latest decision per artifact type is the current workflow state; the full event history remains append-only.

## API contract

`GET /api/outreach/{geoid}/review` returns `nourishos.outreach_review.v1`:

- artifact states and decision counts
- latest decision per artifact
- newest-first bounded history
- persistence metadata and errors
- explicit boundary text

`POST /api/outreach/{geoid}/review` accepts:

```json
{
  "artifact_type": "email",
  "action": "approved",
  "actor": "operator name or role",
  "notes": "verification notes"
}
```

The response returns the stored event and recomputed review state. Validation failures return controlled 400 responses; persistence failures return controlled 503 responses.

`GET /api/review-queue?limit=25` returns `nourishos.outreach_review_queue.v1` for the highest-ranked leads:

- per-geography queue status (`needs_changes`, `blocked_by_rejection`, `partially_reviewed`, `unreviewed`, `ready_for_manual_handoff`)
- latest state and compact decision metadata for each artifact type
- approved/open counts, queue counts and per-artifact counts
- newest-first bounded history, persistence metadata and errors

The dedicated React queue at `/?view=review-queue` supports reviewer/token entry, notes, queue-status/artifact/GEOID filters, reload, tract navigation and explicit approve/request-changes/reject actions. It treats snapshots with read errors as unavailable and disables decisions rather than presenting uncertain state as unreviewed. `ready_for_manual_handoff` means all four artifacts have approvals; it never means NourishOS may send anything automatically.

## Authentication and rate limits

The console reuses `ROADMAP_OPERATOR_TOKEN` as the prototype operator credential. When the token is configured, or when database-backed review persistence is configured, review reads and writes require `Authorization: Bearer <token>`. Database-backed deployments must configure the token; otherwise protected review operations fail closed with 403. Missing/invalid authentication attempts and writes are rate-limited; valid bearer-authenticated reads do not consume the failed-authentication quota.

In a local demo with no token and no database URL, review operations remain available so the workflow can be evaluated without pretending this is production authentication.

## Persistence

`OUTREACH_REVIEW_DATABASE_URL` enables the SQL operational store using the same adapter as intake, scan events and roadmap activity. Supported forms:

- `sqlite:///data/runtime/outreach-reviews.db` for isolated development/tests
- PostgreSQL URLs for deployment

Without a database URL, `OUTREACH_REVIEW_PATH` controls a JSONL development fallback. JSONL files are owner-read/write-only (`0600`) because notes can contain internal operator observations. Unsupported schemes and write errors fail closed rather than silently falling back to JSONL.

## Remaining production boundaries

Not yet implemented:

- cross-lead assignment, ownership or due-date workflow beyond the current ranked-lead queue
- edit-before-approval compare/final-text snapshots
- per-user identity, roles, SSO or audit-only access
- delivery integrations, quiet-hours policies or send suppression
- immutable approval signatures and production audit separation
- retention/deletion/export workflows

Approval is therefore only a prototype workflow gate. External communications, publication, petitions and funding commitments still require separate human action and verified organizational authority.
