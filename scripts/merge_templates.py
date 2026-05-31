#!/usr/bin/env python3
"""Merge a template into an existing target file without overwriting.

Behavior:
    - If target does not exist: write template (with placeholders intact).
    - If target exists and is JSON: deep-merge keys; do NOT overwrite values.
    - If target exists and is markdown: append any sections from template
      whose `## Heading` line is not already present in target.

Always makes a `.bak.<timestamp>` of an existing target before writing.

Usage:
    python3 merge_templates.py <template_path> <target_path>
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import time
from pathlib import Path


def backup(target: Path) -> Path:
    ts = time.strftime("%Y%m%d-%H%M%S")
    bak = target.with_suffix(target.suffix + f".bak.{ts}")
    shutil.copy2(target, bak)
    return bak


def deep_merge(base: dict, overlay: dict) -> dict:
    """Merge overlay into base. Existing base values win. Lists are deduped+extended."""
    out = dict(base)
    for k, v in overlay.items():
        if k not in out:
            out[k] = v
        elif isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = deep_merge(out[k], v)
        elif isinstance(out[k], list) and isinstance(v, list):
            existing = list(out[k])
            for item in v:
                if item not in existing:
                    existing.append(item)
            out[k] = existing
    return out


def merge_json(template: Path, target: Path) -> None:
    template_data = json.loads(template.read_text(encoding="utf-8"))
    target_data = json.loads(target.read_text(encoding="utf-8"))
    merged = deep_merge(target_data, template_data)
    target.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")


HEADING_RE = re.compile(r"^(##\s+.+)$", re.MULTILINE)


def split_sections(text: str) -> list[tuple[str, str]]:
    """Return list of (heading_line, body) for each `## ...` section."""
    parts = HEADING_RE.split(text)
    sections: list[tuple[str, str]] = []
    if not parts:
        return sections
    for i in range(1, len(parts), 2):
        heading = parts[i]
        body = parts[i + 1] if i + 1 < len(parts) else ""
        sections.append((heading, body))
    return sections


def merge_markdown(template: Path, target: Path) -> None:
    template_text = template.read_text(encoding="utf-8")
    target_text = target.read_text(encoding="utf-8")
    target_headings = {h.strip() for h, _ in split_sections(target_text)}
    additions: list[str] = []
    for heading, body in split_sections(template_text):
        if heading.strip() not in target_headings:
            additions.append(heading + body)
    if additions:
        sep = "\n\n" if not target_text.endswith("\n") else ""
        target.write_text(target_text + sep + "".join(additions), encoding="utf-8")


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    template = Path(sys.argv[1])
    target = Path(sys.argv[2])
    if not template.exists():
        print(f"template not found: {template}", file=sys.stderr)
        return 2

    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(template, target)
        print(f"created {target}")
        return 0

    bak = backup(target)
    print(f"backup: {bak}")

    if target.suffix == ".json":
        merge_json(template, target)
    elif target.suffix == ".md":
        merge_markdown(template, target)
    else:
        print(
            f"merge not supported for {target.suffix}; left target untouched",
            file=sys.stderr,
        )
        return 1
    print(f"merged template into {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
