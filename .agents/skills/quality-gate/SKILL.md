---
name: quality-gate
description: Verify a completed change against the repository's actual checks and acceptance criteria. Use after implementation, review or fixes, including in projects adopting this workflow without the Python scaffold.
---

# Quality Gate

1. Reproduce the acceptance criteria with focused checks during development.
   Before final verification inspect project instructions, manifests, lockfiles,
   CI and check definitions. Review unfamiliar scripts and hooks before running them.
2. Inspect staged, unstaged and untracked files. Preserve any pre-existing user work.
   In this Python template run the complete gate from the repository root in order:

   ```bash
   uv lock --check
   uv run --frozen pre-commit run --all-files
   uv run --frozen mypy
   uv run --frozen pytest
   ```

   In an adopting project, follow its documented gate and CI for the affected
   workspaces. Keep all required checks. Do not assume it uses uv, add a missing
   toolchain or run commands from unrelated projects. When UI behavior changes,
   check the affected states, keyboard interaction and responsive layout if possible.
3. Check `git status --short`, `git diff` and `git diff --cached` again after
   auto-fixing hooks. Inspect new files explicitly. Include intended new files in
   verification because pre-commit can skip untracked files. Review any automatic
   edits and rerun checks on the final content.
4. Fix root causes. Never suppress rules, weaken assertions, change expected outputs
   or remove coverage merely to pass. Rerun the affected checks after a correction
   and the complete required gate before closing.
5. Report acceptance evidence, failed commands and checks that could not run with
   their impact. Distinguish unavailable from inapplicable. Record this in the task
   only if one exists. Never claim success for unexecuted checks.
