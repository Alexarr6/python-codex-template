import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run_export(target: Path, *flags: str, ok: bool = True, source: Path = ROOT) -> str:
    result = subprocess.run(
        [sys.executable, str(source / "tools/export_codex.py"), str(target), *flags],
        capture_output=True,
        text=True,
        cwd=target.parent,
    )
    assert result.returncode == (0 if ok else 2), result.stderr
    return result.stdout + result.stderr


def test_preview_and_portable_core(tmp_path: Path) -> None:
    target = tmp_path / "example project"
    assert "--apply" in run_export(target)
    assert not target.exists()
    run_export(target, "--apply")
    assert (target / "AGENTS.md").is_file()
    assert (target / ".codex/agents/reviewer.toml").is_file()
    skills = target / ".agents/skills"
    assert {p.name for p in skills.iterdir()} == {
        "architecture-decision",
        "library-docs",
        "quality-gate",
        "task-workflow",
    }
    for skill in skills.iterdir():
        assert f"name: {skill.name}\n" in (skill / "SKILL.md").read_text()
        assert (skill / "agents/openai.yaml").is_file()
    assert (skills / "architecture-decision/references/selection-guide.md").is_file()
    assert (target / "tasks/_template.md").is_file()
    assert (target / "tasks/.gitignore").is_file()
    for path in (".codex/config.toml", ".github", ".git", "profiles", "pyproject.toml", "src"):
        assert not (target / path).exists()
    assert "Created 0 files" in run_export(target, "--apply")


def test_optional_profiles_keep_host_instructions_and_settings(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("Local instructions")
    (tmp_path / ".codex").mkdir()
    config = tmp_path / ".codex/config.toml"
    config.write_text('approval_policy = "on-request"')
    run_export(tmp_path, "--frontend", "--context7", "--apply")
    assert (tmp_path / "AGENTS.md").read_text() == "Local instructions"
    assert config.read_text() == 'approval_policy = "on-request"'
    assert (tmp_path / ".agents/skills/frontend-design/LICENSE.txt").is_file()
    assert (tmp_path / ".agents/skills/web-design-guidelines/SKILL.md").is_file()
    assert (tmp_path / "skills-lock.json").is_file()
    example = tmp_path / "profiles/context7/config.toml"
    server = tomllib.loads(example.read_text())["mcp_servers"]["context7"]
    assert server["bearer_token_env_var"] == "CONTEXT7_API_KEY"
    assert set(server["enabled_tools"]) == {"resolve-library-id", "query-docs"}
    assert "http_headers" not in server


@pytest.mark.parametrize("collision", ["skills-lock.json", "tasks", ".codex/agents/reviewer.toml"])
def test_conflicts_abort_before_copy(tmp_path: Path, collision: str) -> None:
    path = tmp_path / collision
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("custom")
    assert "Conflicting" in run_export(tmp_path, "--frontend", "--apply", ok=False)
    assert path.read_text() == "custom"
    assert not (tmp_path / "AGENTS.md").exists()
    assert not (tmp_path / ".agents").exists()


def test_refuse_linked_directory(tmp_path: Path) -> None:
    target = tmp_path / "project"
    target.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (target / ".agents").symlink_to(outside, target_is_directory=True)
    assert "symbolic link" in run_export(target, "--apply", ok=False)
    assert not list(outside.iterdir())
    assert not (target / "AGENTS.md").exists()


def test_refuse_home_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    assert "home directory" in run_export(tmp_path, "--apply", ok=False)
    assert not list(tmp_path.iterdir())


def test_modified_profile_stays_local(tmp_path: Path) -> None:
    source = tmp_path / "source"
    run_export(source, "--context7", "--apply")
    (source / "tools").mkdir()
    shutil.copyfile(ROOT / "tools/export_codex.py", source / "tools/export_codex.py")
    with (source / "profiles/context7/config.toml").open("a") as profile:
        profile.write('http_headers = { Authorization = "synthetic-token" }\n')
    target = tmp_path / "destination"
    output = run_export(target, "--context7", "--apply", source=source, ok=False)
    assert "modified Context7 profile" in output
    assert "synthetic-token" not in output
    assert not target.exists()
