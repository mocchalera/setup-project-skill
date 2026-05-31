#!/usr/bin/env python3
"""Inspect a project for Codex setup state.

Emits a JSON report on stdout describing what currently exists.
Pure read-only — never writes or modifies files.

Usage:
    python3 inspect_project.py [project_root]

If project_root is omitted, uses the current working directory.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


PATHS_TO_INSPECT = [
    "AGENTS.md",
    "goal.md",
    "GOAL.md",
    "docs/project-memory",
    "docs/project-memory/PLANS.md",
    "docs/project-memory/CONTINUITY.md",
    "GEMINI.md",
    ".cursor",
    ".Codex/settings.json",
    ".Codex/settings.local.json",
    ".Codex/skills",
    ".Codex/agents",
    ".Codex/hooks",
    ".Codex/rules",
    ".Codex/state",
    ".gitignore",
    "package.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "package-lock.json",
    "bun.lockb",
    "pyproject.toml",
    "uv.lock",
    "poetry.lock",
    "Cargo.toml",
    "go.mod",
    "Gemfile",
]


def file_info(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    info: dict = {"exists": True, "is_dir": path.is_dir()}
    if path.is_file():
        try:
            info["size"] = path.stat().st_size
            info["lines"] = sum(1 for _ in path.open(encoding="utf-8", errors="ignore"))
        except OSError as e:
            info["error"] = str(e)
    elif path.is_dir():
        try:
            info["entries"] = sorted(p.name for p in path.iterdir())
        except OSError as e:
            info["error"] = str(e)
    return info


def settings_audit(path: Path) -> dict:
    if not path.exists() or not path.is_file():
        return {"present": False}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return {"present": True, "valid_json": False, "error": str(e)}
    perms = data.get("permissions", {}) or {}
    allow = perms.get("allow", []) or []
    deny = perms.get("deny", []) or []
    broad = [r for r in allow if r.strip() in {"Bash(*)", "Write", "Edit"}]
    duplicates = sorted({r for r in allow if allow.count(r) > 1})
    return {
        "present": True,
        "valid_json": True,
        "allow_count": len(allow),
        "deny_count": len(deny),
        "broad_rules": broad,
        "duplicate_rules": duplicates,
        "has_hooks": "hooks" in data,
    }


def detect_project_type(root: Path) -> list[str]:
    hits = []
    if (root / "package.json").exists():
        hits.append("node")
    if (root / "pyproject.toml").exists():
        hits.append("python")
    if (root / "Cargo.toml").exists():
        hits.append("rust")
    if (root / "go.mod").exists():
        hits.append("go")
    if (root / "Gemfile").exists():
        hits.append("ruby")
    return hits


def gitignore_covers_local_settings(root: Path) -> bool:
    gi = root / ".gitignore"
    if not gi.exists():
        return False
    text = gi.read_text(encoding="utf-8", errors="ignore")
    needles = [".Codex/settings.local.json", "settings.local.json", ".Codex/"]
    return any(n in text for n in needles)


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    root = root.resolve()
    if not root.is_dir():
        print(json.dumps({"error": f"not a directory: {root}"}), file=sys.stderr)
        return 1

    report = {
        "root": str(root),
        "project_types": detect_project_type(root),
        "files": {p: file_info(root / p) for p in PATHS_TO_INSPECT},
        "settings_audit": settings_audit(root / ".Codex" / "settings.json"),
        "gitignore_covers_local_settings": gitignore_covers_local_settings(root),
    }
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
