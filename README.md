# setup-project

`setup-project` is a manual Codex skill for initializing or auditing agent project configuration without overwriting existing setup.

It is built around a conservative flow:

1. Inspect existing files.
2. Detect stack and agent configuration.
3. Propose explicit creates, updates, skips, and audit warnings.
4. Apply only after approval.
5. Verify settings, permissions, project memory, and expected tree shape.

## What It Creates

The default `standard` profile uses:

- `AGENTS.md` for compact cross-agent project context
- `goal.md` as the repository North Star
- `docs/project-memory/PLANS.md` for durable planning
- `docs/project-memory/CONTINUITY.md` for session handoff
- `.Codex/settings.json` and `.Codex/settings.local.json.example`
- `.Codex/state/decisions.md`
- `.Codex/rules/project-rules.md`
- `.Codex/hooks/README.md` as documentation only

Hooks are not enabled automatically.

## Install

Clone this repository into your local skills directory, or copy it as a `setup-project` skill folder:

```sh
mkdir -p ~/.agents/skills
git clone https://github.com/mocchalera/setup-project-skill.git ~/.agents/skills/setup-project
```

## Usage

Invoke it manually:

```text
/setup-project
/setup-project --dry-run standard
/setup-project --apply standard
```

With no arguments, the skill treats the run as `--dry-run`.

## Helper Scripts

- `scripts/inspect_project.py` emits a JSON report of the current project setup.
- `scripts/verify_setup.py` runs post-apply checks.
- `scripts/merge_templates.py` merges templates into existing files without blind overwrite.

Read the scripts before running them in a real repository.
