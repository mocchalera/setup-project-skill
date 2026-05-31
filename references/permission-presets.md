# Permission Presets

Safe `permissions` blocks for `.Codex/settings.json`. Pick the smallest preset that lets the project work, then expand on demand.

## Read-only baseline (always safe)

```json
{
  "permissions": {
    "allow": ["Read", "Glob", "Grep", "LS"]
  }
}
```

Good for an audit-only setup or first-day on a new repo.

## Git inspection

Add for projects where you want git status/diff/log without prompts:

```json
{
  "permissions": {
    "allow": [
      "Bash(git status:*)",
      "Bash(git diff:*)",
      "Bash(git log:*)",
      "Bash(git branch:*)",
      "Bash(git show:*)"
    ]
  }
}
```

Note the `:*` specifier — that scopes the allow rule to that subcommand. `Bash(git:*)` is broader and includes `git push`, `git reset --hard`, etc. Avoid the broad form.

## Node / pnpm / npm

```json
{
  "permissions": {
    "allow": [
      "Bash(pnpm install:*)",
      "Bash(pnpm test:*)",
      "Bash(pnpm lint:*)",
      "Bash(pnpm typecheck:*)",
      "Bash(pnpm build:*)"
    ]
  }
}
```

## Python (uv / poetry)

```json
{
  "permissions": {
    "allow": [
      "Bash(uv sync:*)",
      "Bash(uv run pytest:*)",
      "Bash(uv run ruff:*)",
      "Bash(uv run mypy:*)"
    ]
  }
}
```

## Deny rules — always include

```json
{
  "permissions": {
    "deny": [
      "Bash(rm -rf:*)",
      "Bash(sudo:*)",
      "Bash(curl:* | sh)",
      "Bash(wget:* | sh)",
      "Bash(git push --force:*)",
      "Bash(git push -f:*)"
    ]
  }
}
```

## What NOT to add

- `Bash(*)` — wildcard for all bash. Defeats the point.
- `Write` with no scope — allows writing anywhere on the filesystem.
- `Bash(git:*)` — too broad. Includes destructive subcommands.
- Anything machine-specific or per-user — that goes in `.Codex/settings.local.json`.

## Important

`allowed-tools` (in skill frontmatter) and `permissions.allow` (in settings.json) **expand** what runs without a prompt. They are not restrictions. To **forbid** a tool, you must put it in `permissions.deny`.
