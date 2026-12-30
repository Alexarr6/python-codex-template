import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("architecture-decision", "library-docs", "quality-gate", "task-workflow")
CORE = (
    "AGENTS.md",
    ".codex/agents/reviewer.toml",
    "tasks/_template.md",
    "tasks/README.md",
    "tasks/.gitignore",
    "tasks/active/.gitkeep",
    "tasks/records/.gitkeep",
    ".agents/skills/architecture-decision/references/selection-guide.md",
    *(
        f".agents/skills/{skill}/{file}"
        for skill in SKILLS
        for file in ("SKILL.md", "agents/openai.yaml")
    ),
)
FRONTEND = (
    ".agents/skills/frontend-design/SKILL.md",
    ".agents/skills/frontend-design/LICENSE.txt",
    ".agents/skills/web-design-guidelines/SKILL.md",
    "skills-lock.json",
)
PROFILE = "profiles/context7/config.toml"
CONTEXT7 = ("profiles/context7/README.md", PROFILE)
PUBLIC_PROFILE = """[mcp_servers.context7]
url = "https://mcp.context7.com/mcp"
bearer_token_env_var = "CONTEXT7_API_KEY"
enabled_tools = ["resolve-library-id", "query-docs"]
"""


def checked_path(root: Path, relative: str) -> Path:
    path = root
    for part in Path(relative).parts:
        path /= part
        if path.is_symlink():
            raise ValueError(f"Refusing a symbolic link: {path}")
    return path


def export(target: Path, files: tuple[str, ...], *, apply: bool) -> None:
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError("Choose a directory, not a file or symbolic link.")
    root = target.resolve()
    if root == Path.home().resolve():
        raise ValueError("Choose a project directory instead of the home directory.")
    if root == ROOT or ROOT in root.parents:
        raise ValueError("Choose a destination outside the template.")
    pending: dict[Path, bytes] = {}
    conflicts = []
    for relative in files:
        source = checked_path(ROOT, relative)
        if not source.is_file():
            raise ValueError(f"Missing template file: {relative}")
        content = source.read_bytes()
        if relative == PROFILE and content.replace(b"\r\n", b"\n") != PUBLIC_PROFILE.encode():
            raise ValueError("Refusing to export a modified Context7 profile.")
        dest = checked_path(root, relative)
        if dest.is_file():
            if relative == "AGENTS.md":
                print("keep AGENTS.md (review project instructions separately)")
                continue
            if dest.stat().st_size == len(content) and dest.read_bytes() == content:
                print(f"same {relative}")
                continue
        if dest.exists() or any(p.exists() and not p.is_dir() for p in dest.parents):
            conflicts.append(relative)
            continue
        pending[dest] = content
        print(f"add  {relative}")

    if conflicts:
        raise ValueError("Conflicting paths, no files written: " + ", ".join(conflicts))
    if not apply:
        print(f"Preview: {len(pending)} new files. Use --apply to write them.")
        return
    for dest, content in pending.items():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as file:
            file.write(content)
    print(f"Created {len(pending)} files.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Preview or copy the Codex workflow.", allow_abbrev=False
    )
    parser.add_argument("target", type=Path, help="Destination project or new directory")
    parser.add_argument("--frontend", action="store_true", help="Include the two UI skills")
    parser.add_argument("--context7", action="store_true", help="Include inactive MCP examples")
    parser.add_argument("--apply", action="store_true", help="Create missing files after preflight")
    args = parser.parse_args()
    files = CORE
    if args.frontend:
        files += FRONTEND
    if args.context7:
        files += CONTEXT7
    try:
        export(args.target, files, apply=args.apply)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
