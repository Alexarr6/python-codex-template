# Strict safety profile

This optional profile adds a tested, best-effort hook for repositories that interact
with databases, infrastructure, credentials, or production deployment tooling. The
vanilla baseline relies on Codex approvals and sandboxing plus external controls, so do
not enable this profile only as a precaution.

## Enable it

Review `guard_destructive.py`, then append this project-local configuration to
`.codex/config.toml`:

```toml
[[hooks.PreToolUse]]
matcher = "^(Bash|apply_patch)$"

[[hooks.PreToolUse.hooks]]
type = "command"
command = '/usr/bin/env python3 "$(git rev-parse --show-toplevel)/profiles/strict_safety/guard_destructive.py"'
timeout = 5
statusMessage = "Checking repository safety policy"
```

Restart Codex and approve the repository hook through `/hooks`. Keep the profile tests
when enabling it, and adapt the recognized database and deployment commands to the
actual project rather than growing a generic command parser indefinitely.

## Scope and limitations

The supplied policy blocks force-push, branch deletion, direct destructive SQL and
known destructive migrations, explicit production deployments, and writes to common
secret-file paths. It does not cover every Codex tool or shell spelling and is not a
security boundary.

Use branch protection, required CI, secret scanning, credentials outside the repository,
and read-only database roles as the real controls. Developers should execute reviewed
destructive data operations manually.
