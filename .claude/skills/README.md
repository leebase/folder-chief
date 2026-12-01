# Agent Skills

This directory holds specialized skills for Folder Chief following the open **Agent Skills `SKILL.md` standard**.

## Structure

Each skill lives in its own subdirectory containing a `SKILL.md` file:

```
.claude/skills/
├── README.md
└── <skill-name>/
    └── SKILL.md
```

## Cross-harness discovery

- **Claude Code**: Discovers skills located in `.claude/skills/`.
- **OpenCode**: Reads `.claude/skills/` natively.
- **Codex CLI**: Discovers skills in `.codex/skills/`. Folder Chief can link `.claude/skills/` to `.codex/skills/` on request.
- **Gemini CLI**: Discovers skills in `.gemini/skills/`. Folder Chief can link `.claude/skills/` to `.gemini/skills/` on request.

## Product skills and owner skills

This directory holds skills that ship with the product. Skills the owner teaches Chief are owner data and live in `brain/skills/<name>/SKILL.md`, in the same format, so they are backed up with the vault and untouched by product upgrades. Chief reads `brain/skills/index.md` and follows a matching active skill without any harness discovery. On the owner's request Chief can copy an active owner skill here so the harness lists it; the copy in `brain/skills/` stays the authority. See `chief/jobs/skill-builder.md`.

## Authoring rules

- Skills must be plain Markdown instructions.
- Skills must never contain embedded secrets, tokens, or credentials.
- Shims or links to other harnesses must never drift from the canonical definitions here.
