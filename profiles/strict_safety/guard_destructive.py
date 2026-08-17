#!/usr/bin/env python3
"""Block a narrow set of destructive Codex tool calls in the strict-safety profile.

This hook is a best-effort guardrail, not a replacement for sandboxing, protected
branches, read-only database roles, or production access controls.
"""

from __future__ import annotations

import json
import re
import shlex
import sys
from dataclasses import dataclass
from pathlib import PurePath
from typing import Any


@dataclass(frozen=True, slots=True)
class PolicyViolation:
    """A blocked operation and the user-facing reason for blocking it."""

    code: str
    reason: str


_SQL_CLIENTS = {"psql", "mysql", "mariadb", "sqlite3", "duckdb"}
_MUTATING_FILE_COMMANDS = {"cp", "install", "mv", "rm", "sed", "tee", "touch"}
_SHELL_SEPARATORS = {"&", "&&", ";", "|", "||"}
_DESTRUCTIVE_SQL = re.compile(
    r"\b(?:drop\s+(?:database|schema|table)|truncate(?:\s+table)?|delete\s+from|"
    r"alter\s+table\b.*\bdrop\s+column)\b",
    re.IGNORECASE | re.DOTALL,
)
_PATCH_PATH = re.compile(r"^(?:\*\*\* (?:Add|Update|Delete) File:|--- a/|\+\+\+ b/)\s*(.+)$")
_REDIRECTION_PATH = re.compile(r"(?:^|\s)(?:>|>>)\s*([^\s;&|]+)")


def _tokens(command: str) -> list[str]:
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|")
        lexer.whitespace_split = True
        lexer.commenters = ""
        return list(lexer)
    except ValueError:
        return command.split()


def _basename(token: str) -> str:
    return PurePath(token.rstrip(";,")).name.lower()


def _command_segments(tokens: list[str]) -> list[list[str]]:
    segments: list[list[str]] = []
    current: list[str] = []
    for token in tokens:
        if token in _SHELL_SEPARATORS:
            if current:
                segments.append(current)
                current = []
            continue
        current.append(token)
    if current:
        segments.append(current)
    return segments


def _effective_command(segment: list[str]) -> list[str]:
    command = list(segment)
    while command and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", command[0]):
        command.pop(0)

    if command and _basename(command[0]) in {"command", "nohup", "sudo"}:
        command.pop(0)
        while command and command[0].startswith("-"):
            command.pop(0)

    if command and _basename(command[0]) == "env":
        command.pop(0)
        while command and (
            command[0].startswith("-") or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", command[0])
        ):
            command.pop(0)

    if command and _basename(command[0]) in {"poetry", "uv"}:
        lowered = [token.lower() for token in command]
        if "run" in lowered:
            return command[lowered.index("run") + 1 :]
    return command


def _effective_commands(tokens: list[str]) -> list[list[str]]:
    return [
        command for segment in _command_segments(tokens) if (command := _effective_command(segment))
    ]


def _is_secret_path(value: str) -> bool:
    cleaned = value.strip("'\";, ")
    name = PurePath(cleaned).name.lower()
    if name == ".env.example":
        return False
    if name == ".env" or name.startswith(".env."):
        return True
    if name in {"credentials.json", "id_ed25519", "id_rsa", "service-account.json"}:
        return True
    if name.startswith("secrets.") or name.startswith("service-account-"):
        return True
    return PurePath(name).suffix in {".key", ".p12", ".pem", ".pfx"}


def _git_violation(tokens: list[str]) -> PolicyViolation | None:
    for command in _effective_commands(tokens):
        if _basename(command[0]) != "git":
            continue
        arguments = [token.lower() for token in command[1:]]
        if "push" in arguments:
            push_index = arguments.index("push")
            push_args = arguments[push_index + 1 :]
            if any(arg == "-f" or arg.startswith("--force") for arg in push_args):
                return PolicyViolation("git-force-push", "Force-push is forbidden by policy.")
            if "--delete" in push_args or any(arg.startswith(":") for arg in push_args):
                return PolicyViolation(
                    "git-delete-remote-branch",
                    "Deleting remote branches is forbidden by policy.",
                )
        if "branch" in arguments:
            branch_index = arguments.index("branch")
            branch_args = arguments[branch_index + 1 :]
            if any(arg in {"-d", "-D", "--delete"} for arg in branch_args):
                return PolicyViolation(
                    "git-delete-local-branch",
                    "Deleting local branches is forbidden by policy.",
                )
    return None


def _sql_violation(command: str, tokens: list[str]) -> PolicyViolation | None:
    commands = _effective_commands(tokens)
    executables = {_basename(item[0]) for item in commands}
    for item in commands:
        if _basename(item[0]) == "docker" and "exec" in [token.lower() for token in item]:
            executables.update(_basename(token) for token in item)
    if executables & _SQL_CLIENTS and _DESTRUCTIVE_SQL.search(command):
        return PolicyViolation(
            "destructive-sql",
            "Destructive SQL must be reviewed and executed manually by the developer.",
        )

    for item in commands:
        joined = " ".join(token.lower() for token in item)
        destructive_migrations = (
            "alembic downgrade",
            "prisma migrate reset",
            "manage.py flush",
            "django-admin flush",
        )
        if any(joined.startswith(pattern) for pattern in destructive_migrations):
            return PolicyViolation(
                "destructive-migration",
                "Destructive migration commands are forbidden by repository policy.",
            )
    return None


def _production_deploy_violation(command: str, tokens: list[str]) -> PolicyViolation | None:
    lowered = command.lower()
    commands = _effective_commands(tokens)
    executables = {_basename(item[0]) for item in commands}

    if "vercel" in executables and any(token.lower().startswith("--prod") for token in tokens):
        return PolicyViolation("production-deploy", "Production deployments are forbidden.")

    mentions_production = bool(
        re.search(r"(?:^|[-_/=\s])(prod|production)(?:$|[-_/=\s.])", lowered)
    )
    deployment_tools = {"argocd", "fly", "helm", "kubectl", "serverless", "terraform"}
    deployment_verbs = {"apply", "deploy", "destroy", "install", "sync", "upgrade"}
    if mentions_production and executables & deployment_tools:
        if any(token.lower() in deployment_verbs for token in tokens):
            return PolicyViolation("production-deploy", "Production deployments are forbidden.")
    return None


def _secret_write_violation(command: str, tokens: list[str]) -> PolicyViolation | None:
    for match in _REDIRECTION_PATH.finditer(command):
        if _is_secret_path(match.group(1)):
            return PolicyViolation("secret-write", "Writing secret files is forbidden.")

    executables = {_basename(item[0]) for item in _effective_commands(tokens)}
    if executables & _MUTATING_FILE_COMMANDS and any(_is_secret_path(token) for token in tokens):
        return PolicyViolation("secret-write", "Modifying secret files is forbidden.")
    return None


def _patch_violation(command: str) -> PolicyViolation | None:
    for line in command.splitlines():
        match = _PATCH_PATH.match(line)
        if match and _is_secret_path(match.group(1)):
            return PolicyViolation("secret-write", "Modifying secret files is forbidden.")
    return None


def find_violation(tool_name: str, tool_input: Any) -> PolicyViolation | None:
    """Return the first policy violation found in a supported tool call."""

    if not isinstance(tool_input, dict):
        return None
    command = tool_input.get("command")
    if not isinstance(command, str):
        return None

    if tool_name == "apply_patch":
        return _patch_violation(command)
    if tool_name != "Bash":
        return None

    tokens = _tokens(command)
    checks = (
        _git_violation(tokens),
        _sql_violation(command, tokens),
        _production_deploy_violation(command, tokens),
        _secret_write_violation(command, tokens),
    )
    return next((violation for violation in checks if violation is not None), None)


def evaluate_event(payload: Any) -> PolicyViolation | None:
    """Evaluate a Codex PreToolUse payload."""

    if not isinstance(payload, dict):
        return None
    tool_name = payload.get("tool_name")
    if not isinstance(tool_name, str):
        return None
    return find_violation(tool_name, payload.get("tool_input"))


def main() -> int:
    """Read one hook event from stdin and emit a Codex denial when necessary."""

    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return 0

    violation = evaluate_event(payload)
    if violation is None:
        return 0

    output = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"[{violation.code}] {violation.reason}",
        }
    }
    json.dump(output, sys.stdout)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
