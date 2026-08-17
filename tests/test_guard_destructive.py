from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

HOOK_PATH = Path(__file__).parents[1] / "profiles" / "strict_safety" / "guard_destructive.py"


def _load_hook() -> ModuleType:
    spec = importlib.util.spec_from_file_location("guard_destructive", HOOK_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


HOOK = _load_hook()


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        "git push origin main",
        "terraform plan -var-file=production.tfvars",
        "printf 'DROP TABLE users' > docs/example.sql",
        "cp .env.example /tmp/example",
        "echo git push --force",
        "echo psql -c DROP TABLE users",
        "echo cp .env",
    ],
)
def test_allows_safe_shell_commands(command: str) -> None:
    assert HOOK.find_violation("Bash", {"command": command}) is None


@pytest.mark.parametrize(
    ("command", "code"),
    [
        ("git push origin main --force-with-lease", "git-force-push"),
        ("sudo git push origin main --force", "git-force-push"),
        ("git branch -D obsolete", "git-delete-local-branch"),
        ("git push origin --delete obsolete", "git-delete-remote-branch"),
        ('psql "$DATABASE_URL" -c "DROP TABLE users"', "destructive-sql"),
        ('env DATABASE_URL=x psql -c "DELETE FROM users"', "destructive-sql"),
        ('docker exec db psql -c "TRUNCATE users"', "destructive-sql"),
        ("uv run alembic downgrade -1", "destructive-migration"),
        ("vercel --prod", "production-deploy"),
        ("vercel --prod=true", "production-deploy"),
        ("kubectl --context production apply -f deployment.yml", "production-deploy"),
        ("printf token > .env.local", "secret-write"),
    ],
)
def test_blocks_destructive_shell_commands(command: str, code: str) -> None:
    violation = HOOK.find_violation("Bash", {"command": command})

    assert violation is not None
    assert violation.code == code


def test_blocks_secret_patch() -> None:
    patch = "*** Begin Patch\n*** Update File: .env\n@@\n-old\n+new\n*** End Patch"

    violation = HOOK.find_violation("apply_patch", {"command": patch})

    assert violation is not None
    assert violation.code == "secret-write"


def test_allows_env_example_patch() -> None:
    patch = "*** Begin Patch\n*** Add File: .env.example\n+TOKEN=\n*** End Patch"

    assert HOOK.find_violation("apply_patch", {"command": patch}) is None


def test_cli_emits_codex_denial_shape() -> None:
    payload = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": "git push --force origin main"},
    }

    result = subprocess.run(
        [sys.executable, str(HOOK_PATH)],
        input=json.dumps(payload),
        capture_output=True,
        check=True,
        text=True,
    )

    output = json.loads(result.stdout)
    decision = output["hookSpecificOutput"]
    assert decision["hookEventName"] == "PreToolUse"
    assert decision["permissionDecision"] == "deny"
