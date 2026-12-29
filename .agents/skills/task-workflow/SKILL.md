---
name: task-workflow
description: Coordinate durable or high-risk software work with a persistent repository record, explicit phases, compact delegation handoffs, and an auditable closeout. Use for multi-session work, architecture or public-contract decisions, migrations, security-sensitive changes, audit needs, or handoffs that must survive conversation compaction. Do not use merely because a change touches several files or needs documentation research.
---

# Task Workflow

1. Confirm that the task needs durable state. Ordinary localized or single-session work
   should use the main conversation and plan without creating a repository record.
2. Copy `tasks/_template.md` to `tasks/active/<YYYY-MM-DD-short-slug>.md`.
3. Write the goal, observable acceptance criteria, included and excluded scope, and
   known constraints before implementation. Record the checkout, branch, starting
   revision and sole writer when work can move across sessions or machines.
4. Inspect only relevant files. Record facts, installed versions, primary sources,
   uncertainties, and material decisions; do not copy the conversation.
5. Update `phase` only when completing a phase: `analysis`, `research`, `plan`,
   `implementation`, `review`, `verification`, then `complete`.
6. Before delegation, send a self-contained handoff containing the goal, scope,
   relevant paths, approved plan, constraints, acceptance criteria, and verification
   commands. Include any uncommitted changes the next checkout will lack. Active
   records are local. Share only a sanitized summary across machines. Do not
   delegate unresolved product or architecture decisions.
7. Add only useful conclusions from a subagent to the task record. Keep raw logs and
   large file contents out of the main thread and record.
8. After implementation, use the repository reviewer and `$quality-gate`. Resolve or
   explicitly record every material finding.
9. On completion, set `status: done` and `phase: complete`. Move a sanitized record to
   `tasks/records/` only for architecture, public contracts, migrations, security,
   incidents, multi-PR work, or audit needs. Otherwise remove the operational record.
10. Create or link an ADR when a decision changes architecture, compatibility, public
   contracts, or long-term constraints.

Never store credentials, private logs, production data, or conversation transcripts in
task records.
