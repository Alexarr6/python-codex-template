# Task records

Use a task record only for multi-session work, architecture or public-contract
decisions, migrations, security-sensitive changes, audit needs, or handoffs that must
survive the conversation. Touching several files or consulting external documentation
does not by itself justify a record.

## Lifecycle

1. Copy `_template.md` to `active/YYYY-MM-DD-short-slug.md`.
2. Complete the goal, acceptance criteria, boundaries, evidence, and plan.
3. Update `phase` only at phase boundaries.
4. Record decisions and verification results, not the conversation transcript.
5. At completion, delete the operational record unless architecture, public contracts,
   migrations, security, incidents, multi-PR work, or audit needs give it durable value.
6. Promote architecture decisions to `docs/adr/` and link them from the record.

Allowed statuses are `active`, `blocked`, and `done`. Allowed phases are `analysis`,
`research`, `plan`, `implementation`, `review`, `verification`, and `complete`.

The `active/` directory is ignored by Git. Files under `records/` are intentionally
versioned and must not contain secrets, private logs, or transient debugging output.
