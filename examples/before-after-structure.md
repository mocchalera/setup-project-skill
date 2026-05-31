# Before / After Structure

What a repo looks like before and after running `/setup-project --apply` with each profile.

## Before (typical fresh repo)

```
my-app/
├── package.json
├── src/
├── tests/
└── README.md
```

No `AGENTS.md`, no `goal.md`, no `.Codex/`.

## After: `minimal` profile

```
my-app/
├── AGENTS.md
├── goal.md
├── .Codex/
│   ├── settings.json
│   └── settings.local.json.example
├── .gitignore                # updated: adds .Codex/settings.local.json
├── package.json
├── src/
├── tests/
└── README.md
```

## After: `standard` profile (recommended default)

```
my-app/
├── AGENTS.md
├── goal.md
├── docs/
│   └── project-memory/
│       ├── PLANS.md
│       └── CONTINUITY.md
├── .Codex/
│   ├── settings.json
│   ├── settings.local.json.example
│   ├── state/
│   │   └── decisions.md
│   ├── rules/
│   │   └── project-rules.md
│   └── hooks/
│       └── README.md          # docs only — hooks NOT enabled
├── .gitignore
├── package.json
├── src/
├── tests/
└── README.md
```

## After: `full` profile

```
my-app/
├── AGENTS.md
├── goal.md
├── docs/
│   └── project-memory/
│       ├── PLANS.md
│       └── CONTINUITY.md
├── .Codex/
│   ├── settings.json
│   ├── settings.local.json.example
│   ├── state/
│   │   └── decisions.md
│   ├── rules/
│   │   └── project-rules.md
│   ├── skills/
│   │   ├── project-health/
│   │   │   └── SKILL.md
│   │   ├── update-memory/
│   │   │   └── SKILL.md
│   │   └── write-spec/
│   │       └── SKILL.md
│   └── hooks/
│       └── README.md
└── ...
```

## What stays the same in audit mode

If the repo already has `.Codex/`, the skill switches to **audit mode**. Output is a report, not a diff:

```
[OK]    AGENTS.md (137 lines, under cap)
[OK]    .Codex/settings.json (parses, 5 allow rules, 2 deny rules)
[WARN]  .Codex/settings.json contains "Bash(*)" — too broad
[WARN]  .Codex/settings.local.json is NOT in .gitignore
[INFO]  .Codex/skills/foo/ has no description in frontmatter
[OK]    goal.md present and short
[OK]    docs/project-memory/PLANS.md present
[OK]    docs/project-memory/CONTINUITY.md present
```

The user then chooses which warnings to act on. The skill never auto-fixes warnings — fixes go through a fresh inspect → plan → apply cycle.
