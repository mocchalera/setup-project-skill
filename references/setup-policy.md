# Setup Policy

The inspect → plan → apply → verify policy in detail. Follow this on every run.

## Why a policy

`setup-project` touches project memory files, `.Codex/settings.json`, hooks, and skills directories. A naive "always overwrite" implementation turns into a destructive tool the second it runs against a real project. The policy exists so the skill is safe to run repeatedly — including on projects that already have an evolved `.Codex/` setup.

## Inspect

Read everything before deciding anything.

| Path | What to learn |
|---|---|
| `AGENTS.md` | Cross-agent README — merge, do not replace |
| `goal.md` | North Star — preserve and keep short |
| `docs/project-memory/PLANS.md` | Durable plan — append/merge, do not replace |
| `docs/project-memory/CONTINUITY.md` | Current handoff — update narrowly |
| `.Codex/settings.json` | Existing permissions, hooks, env — must be preserved |
| `.Codex/settings.local.json` | Per-user — never touch unless asked |
| `.Codex/skills/` | Existing skills — list, do not delete |
| `.Codex/agents/` | Existing subagents |
| `.Codex/hooks/` | Existing hook scripts |
| `.Codex/rules/` | Existing rules |
| `.Codex/state/` | Existing agent-local state |
| `.gitignore` | Confirm `.Codex/settings.local.json` is ignored |
| `package.json` etc. | Detect project type |

## Plan

Output a diff list. Categories:

- `[CREATE]` — new file, full content shown
- `[UPDATE]` — existing file, unified diff shown
- `[SKIP]` — file already correct, no change
- `[AUDIT]` — file present but with issues to flag

Do not collapse multiple `[UPDATE]`s into "I'll update some files." Be explicit per file.

## Apply

Apply only after the user says yes. Per file:

1. Make a backup at `<path>.bak.<timestamp>` if the file already exists.
2. For markdown files (`goal.md`, `AGENTS.md`, `docs/project-memory/*.md`, etc.): prefer **append** of new sections. If the user wants a section replaced, ask before doing it.
3. For JSON (`settings.json`): merge keys. Never overwrite the whole object.
4. For directories (`.Codex/skills/<name>/`): only create the directory if it does not exist. Never delete sibling skills.

Stop and ask if any step would lose data that was not in the proposed plan.

## Verify

After applying, run all of these. Report each result.

| Check | Pass criteria |
|---|---|
| JSON parse | `.Codex/settings.json` and `.Codex/settings.local.json` parse without error |
| Duplicate permissions | No duplicate entries in `permissions.allow` / `permissions.deny` |
| Broad permissions | No `Bash(*)`, no unrestricted `Write` |
| Secrets | No string matching `api_key`, `secret`, `token`, `password` in `settings.json` |
| Local in gitignore | `.Codex/settings.local.json` matched by `.gitignore` |
| AGENTS.md size | Under 200 lines |
| North Star | `goal.md` exists and stays short enough to read every session |
| Project memory | `docs/project-memory/PLANS.md` and `docs/project-memory/CONTINUITY.md` exist for `standard` / `full` |
| Tree shape | Expected directories exist for the chosen profile |
| Backup integrity | All `.bak.<timestamp>` files readable |

If anything fails, report the failure. Do not silently re-edit. Offer a fix as a follow-up.

## Idempotency

Running the skill twice in `--dry-run` mode must produce the same plan both times (modulo timestamps). If running it a second time proposes new changes that were not applied, the plan is wrong — fix the plan before applying.

## When to refuse

Refuse to proceed and ask the user if:

- `.Codex/` exists and looks managed by another tool (e.g. a harness/plugin)
- The repo has uncommitted changes touching `.Codex/` or `AGENTS.md`
- The user is in someone else's worktree they did not create
- Hooks already exist that you do not understand
