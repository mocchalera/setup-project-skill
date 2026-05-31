# Common Gotchas

Things that bite people who scaffold `.Codex/` setups.

## `disable-model-invocation: true` blocks auto-discovery

Setting this in skill frontmatter means Codex cannot auto-invoke the skill. The user must run it explicitly (e.g. `/setup-project`).

That is a feature for skills with side effects — like setup-project itself — but it means **you cannot rely on `description` triggering the skill from natural language**. Stuffing the description with keywords does not help: Codex only sees this skill when the user names it.

If you want a skill to be auto-discovered, do not set `disable-model-invocation`. If you want it manual-only, do set it — and write the description for humans, not for the model's auto-selection logic.

## `allowed-tools` is not a restriction

`allowed-tools` in skill frontmatter and `permissions.allow` in `settings.json` both **expand** the set of tools that can run without a permission prompt. They do not limit what the model is allowed to call.

To actually forbid a tool, use `permissions.deny`. See [permission-presets.md](permission-presets.md).

## `version` and `priority` frontmatter keys do not exist

Some online examples show:

```yaml
---
name: foo
version: 2.0
priority: high
---
```

These keys are not part of the skill spec. They will be silently ignored. Do not include them in templates — readers will copy them and assume they do something.

## `.Codex/settings.json` is shared, `.Codex/settings.local.json` is not

`settings.json` is committed to git and shared with the team. Do not write secrets, API keys, or per-user paths into it.

Per-user / per-machine config goes in `.Codex/settings.local.json`. Confirm `.Codex/settings.local.json` is in `.gitignore` before writing anything to it.

If you publish a sample, name it `settings.local.json.example` so it does not accidentally get loaded.

## Hooks should not be enabled at scaffold time

Hooks run shell commands automatically on PreToolUse, PostToolUse, etc. They are powerful and can lock the agent out of the project if misconfigured.

The setup-project skill scaffolds `.Codex/hooks/README.md` documenting available hooks but never writes hook entries into `settings.json` automatically. Enabling hooks should be a separate, explicit step the user opts into.

## Keep always-loaded context short

Keep `AGENTS.md` under ~200 lines and push detail into `.Codex/skills/`, `.Codex/rules/`, or `docs/`.

## Do not duplicate project memory

`goal.md`, `docs/project-memory/PLANS.md`, and `docs/project-memory/CONTINUITY.md` have separate jobs. Keep the North Star in `goal.md`, durable milestones in `PLANS.md`, and current handoff state in `CONTINUITY.md`.

If `.Codex/state/` also exists, treat it as agent-local state. Do not copy the same plan into both places.

## SKILL.md gets read in full when the skill activates

Keep SKILL.md under ~500 lines. Push templates, references, examples, and scripts into separate files inside the skill folder — they only load when the skill chooses to read them.

## `allowed-tools` syntax uses tool names

Correct:

```yaml
allowed-tools: Read Grep Glob LS Bash(git status:*) Bash(git diff:*)
```

Incorrect (these are not real tool names):

```yaml
allowed-tools: file-create file-edit bash
```

## Cross-agent README: `AGENTS.md` is not tool-specific

`AGENTS.md` is a community convention shared across Codex, Cursor, Jules, Gemini CLI, and others. Put cross-agent setup commands, code style, and security notes there. Put tool-specific features in `.Codex/skills/`, `.Codex/hooks/`, or `.Codex/rules/`.

Duplicating tool-specific procedures into `AGENTS.md` confuses other agents that read it.
