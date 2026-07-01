# CLAUDE.md

Guidance for AI assistants (Claude Code and others) working in this repository.

## What this is

This is **Anthropic's collection of example Agent Skills** for Claude. A *skill* is a folder
of instructions, scripts, and resources that Claude loads dynamically to perform a
specialized task in a repeatable way. This repo is both a reference library of production and
demonstration skills **and** a Claude Code plugin marketplace.

There is no application to build or test here — the "source code" is the skills themselves
(Markdown + bundled scripts). Work in this repo is almost always **authoring or editing
skills**, not compiling a program.

## Repository layout

```
skills/                 # one folder per skill, each self-contained
├── <skill-name>/
│   ├── SKILL.md         # required: YAML frontmatter + instructions (the skill's entry point)
│   ├── LICENSE.txt      # optional per-skill license
│   ├── reference.md …   # optional supporting docs loaded on demand
│   ├── scripts/         # optional executable helpers (mostly Python; also shell/node)
│   └── assets/          # optional templates/fonts/images
├── spec/                # Agent Skills specification (now hosted at agentskills.io)
├── template/SKILL.md    # minimal starting template for a new skill
├── .claude-plugin/
│   └── marketplace.json # plugin marketplace manifest — groups skills into installable plugins
├── skill-instruction-building-parameters.md  # house style guide for writing SKILL.md files
├── README.md            # human-facing overview + install instructions
└── THIRD_PARTY_NOTICES.md
```

Skills currently included: `algorithmic-art`, `brand-guidelines`, `canvas-design`,
`claude-api`, `doc-coauthoring`, `docx`, `frontend-design`, `internal-comms`, `mcp-builder`,
`pdf`, `pptx`, `skill-creator`, `slack-gif-creator`, `theme-factory`,
`web-artifacts-builder`, `webapp-testing`, `xlsx`.

The document skills (`docx`, `pdf`, `pptx`, `xlsx`) are **source-available, not open source**
(Proprietary — see each folder's `LICENSE.txt`). Most other skills are Apache 2.0. Always
check the skill's own `LICENSE.txt` / `SKILL.md` `license:` field before reusing code.

## Anatomy of a skill

Every skill is a folder whose entry point is `SKILL.md`:

```markdown
---
name: skill-identifier          # kebab-case, matches the folder name
description: What it does + explicit "when to use" triggers   # the single most important field
license: Apache-2.0             # optional; document skills use "Proprietary. LICENSE.txt has terms"
---

# Skill Title

Instructions Claude follows when the skill is active…
```

**Progressive disclosure** — a skill is consumed at three loading levels; write to the level,
not past it (see `skill-instruction-building-parameters.md` for the full house style):

1. **Metadata** (`name` + `description`) — always in context (~100 words). This is the *only*
   thing Claude sees when deciding whether to trigger the skill. Make the `description`
   concrete about *what it does* and *when to use it*.
2. **`SKILL.md` body** — loaded when the skill triggers. Keep it under **~500 lines**; it is
   the operating manual.
3. **Bundled resources** (`scripts/`, `references/`, `assets/`) — loaded or executed only
   when needed. Effectively unlimited size; use them to keep the body lean.

## Working conventions

- **Creating or improving a skill?** Use the `skill-creator` skill (`skills/skill-creator/`) —
  it drives the draft → test → eval → iterate loop and includes a description-optimizer.
- **Editing an existing skill:** change only that skill's folder. Skills are self-contained;
  don't introduce cross-skill imports.
- **Start new skills from `template/SKILL.md`.** Name the folder in kebab-case and set the
  frontmatter `name` to match.
- **House style:** follow `skill-instruction-building-parameters.md` when authoring or
  restructuring a `SKILL.md` (required output structure, trigger-writing, altitude of
  instructions).
- **Bundled scripts** are helpers invoked from the skill's instructions — keep them small and
  self-contained. Python is the most common; some skills use shell or node. There is no
  repo-wide build, test, or dependency-install step.
- **Do not commit** `.DS_Store`, `__pycache__/`, `.idea/`, `.vscode/` (see `.gitignore`).

## Marketplace / plugins

`/.claude-plugin/marketplace.json` groups skills into installable Claude Code plugins:

- `document-skills` — `xlsx`, `docx`, `pptx`, `pdf`
- `example-skills` — the creative / technical / enterprise demo skills
- `claude-api` — the Claude API & SDK documentation skill

When you **add a new skill**, also add its `./skills/<name>` path to the appropriate plugin's
`skills` array in `marketplace.json`, or it won't be installable via the marketplace.

Install (from Claude Code): `/plugin marketplace add anthropics/skills`, then
`/plugin install document-skills@anthropic-agent-skills` (or `example-skills`).

## Notes

- The canonical Agent Skills spec lives at <https://agentskills.io/specification>; `spec/`
  in this repo just points there.
- These skills are provided for demonstration/educational purposes; Claude's live behavior
  may differ from a given skill's implementation.
