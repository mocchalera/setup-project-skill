#!/usr/bin/env python3
"""Verify a Codex project setup against the policy checks.

Exit code:
    0 — all checks passed
    1 — one or more checks failed (details on stderr)

Usage:
    python3 verify_setup.py [project_root]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


AGENTS_MD_LINE_CAP = 200
GOAL_MD_LINE_CAP = 80
SECRET_TOKENS = ("api_key", "apikey", "secret", "password", "token")
BROAD_ALLOW_RULES = {"Bash(*)", "Write", "Edit"}


def check(name: str, ok: bool, detail: str = "") -> tuple[str, bool, str]:
    return (name, ok, detail)


def verify(root: Path) -> list[tuple[str, bool, str]]:
    results: list[tuple[str, bool, str]] = []

    settings_path = root / ".Codex" / "settings.json"
    settings_data = None
    if settings_path.exists():
        try:
            settings_data = json.loads(settings_path.read_text(encoding="utf-8"))
            results.append(check("settings.json parses", True))
        except json.JSONDecodeError as e:
            results.append(check("settings.json parses", False, str(e)))
    else:
        results.append(check("settings.json present", False, "missing"))

    if isinstance(settings_data, dict):
        perms = settings_data.get("permissions") or {}
        allow = perms.get("allow") or []
        # duplicates
        seen: set[str] = set()
        dups: list[str] = []
        for rule in allow:
            if rule in seen:
                dups.append(rule)
            seen.add(rule)
        results.append(check("no duplicate permissions", not dups, ", ".join(dups)))
        # broad rules
        broad = [r for r in allow if r.strip() in BROAD_ALLOW_RULES]
        results.append(check("no broad permissions", not broad, ", ".join(broad)))
        # secrets
        flat = json.dumps(settings_data).lower()
        leaked = [t for t in SECRET_TOKENS if t in flat]
        results.append(check("no secrets in shared settings", not leaked, ", ".join(leaked)))

    local = root / ".Codex" / "settings.local.json"
    gi = root / ".gitignore"
    if local.exists():
        gi_text = gi.read_text(encoding="utf-8", errors="ignore") if gi.exists() else ""
        covered = any(
            n in gi_text
            for n in (".Codex/settings.local.json", "settings.local.json", ".Codex/")
        )
        results.append(check("settings.local.json gitignored", covered))

    agents_md = root / "AGENTS.md"
    if agents_md.exists():
        lines = sum(1 for _ in agents_md.open(encoding="utf-8", errors="ignore"))
        results.append(
            check(
                f"AGENTS.md under {AGENTS_MD_LINE_CAP} lines",
                lines <= AGENTS_MD_LINE_CAP,
                f"{lines} lines",
            )
        )

    goal_md = root / "goal.md"
    goal_upper = root / "GOAL.md"
    project_memory = root / "docs" / "project-memory"
    plans_md = project_memory / "PLANS.md"
    continuity_md = project_memory / "CONTINUITY.md"

    if goal_md.exists() or goal_upper.exists() or project_memory.exists():
        results.append(
            check(
                "goal.md present",
                goal_md.exists(),
                "" if goal_md.exists() else "expected lowercase goal.md",
            )
        )
        if goal_md.exists():
            lines = sum(1 for _ in goal_md.open(encoding="utf-8", errors="ignore"))
            results.append(
                check(
                    f"goal.md under {GOAL_MD_LINE_CAP} lines",
                    lines <= GOAL_MD_LINE_CAP,
                    f"{lines} lines",
                )
            )

    if project_memory.exists():
        results.append(check("docs/project-memory/PLANS.md present", plans_md.exists()))
        results.append(
            check("docs/project-memory/CONTINUITY.md present", continuity_md.exists())
        )

    return results


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    root = root.resolve()
    results = verify(root)
    failed = 0
    for name, ok, detail in results:
        mark = "OK  " if ok else "FAIL"
        line = f"[{mark}] {name}"
        if detail:
            line += f"  ({detail})"
        if ok:
            print(line)
        else:
            print(line, file=sys.stderr)
            failed += 1
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
