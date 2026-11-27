"""Project-scoped skill installation, without shell hooks or configuration edits."""
from pathlib import Path

ADAPTERS = {"codex": ".agents/skills", "antigravity": ".agents/skills",
            "claude": ".claude/skills", "opencode": ".opencode/skills"}


def install(project, agents, dry_run=False):
    root = Path(project).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Installation target must be an existing project directory")
    sources = Path(__file__).parent / "skills"
    plan = []
    for agent in agents:
        if agent not in ADAPTERS:
            raise ValueError(f"Unknown adapter: {agent}")
        for source in sorted(sources.glob("*/SKILL.md")):
            target = root / ADAPTERS[agent] / source.parent.name / "SKILL.md"
            if target in [t for _, t in plan]:
                continue
            for parent in (target, *target.parents):
                if parent == root:
                    break
                if parent.is_symlink() or getattr(parent, "is_junction", lambda: False)():
                    raise ValueError("Refusing installation through a link or junction")
                if parent.exists() and parent != target and not parent.is_dir():
                    raise ValueError(f"Not a directory: {parent}")
            if not target.resolve().is_relative_to(root):
                raise ValueError("Installation target escapes project")
            if target.exists() and (not target.is_file() or target.read_bytes() != source.read_bytes()):
                raise ValueError(f"Refusing to overwrite existing content: {target}")
            plan.append((source, target))
    if not plan:
        raise ValueError("No skills found for installation")
    if not dry_run:
        for source, target in plan:
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                # Exclusive create prevents overwriting a file created after preflight.
                with target.open("xb") as stream:
                    stream.write(source.read_bytes())
    return [str(target) for _, target in plan]
