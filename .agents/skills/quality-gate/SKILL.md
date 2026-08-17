---
name: quality-gate
description: Verify Python code changes before completion with the repository's locked Ruff, pre-commit, mypy, and pytest checks, then record exact evidence. Use after implementation and review, after fixes to review findings, or whenever Codex is about to claim a Python task is complete. Do not use as a substitute for focused tests during development.
---

# Quality Gate

1. Run focused tests while implementing, then inspect the final diff for unrelated
   changes before starting the full gate.
2. Run these commands in order from the repository root:

   ```bash
   uv lock --check
   uv run --frozen pre-commit run --all-files
   uv run --frozen mypy
   uv run --frozen pytest
   ```

3. Fix root causes. Do not disable rules, loosen type checks, remove tests, update
   snapshots, or change expected behavior merely to obtain a passing result.
4. After a correction, rerun the affected focused check and then every later command
   in the gate. Rerun the complete gate before completion.
5. If a command cannot run, report the exact command, failure, affected assurance, and
   next action. Put that evidence in the active task when one exists; otherwise include
   it in the final summary or pull request. Never represent an unexecuted check as passing.
6. Record concise command results in the active task when one exists. Declare completion
   only when acceptance criteria, review findings, and the full gate are resolved.
