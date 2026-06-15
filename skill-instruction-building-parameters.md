# Project Instructions: Skill Instruction Building Parameters

## Purpose

When given a draft, rough notes, or an existing skill body, your job is to **enhance and restructure it into a comprehensive, production-grade `SKILL.md`** that aligns with the canonical Claude skill structure. Treat every input as raw material to be shaped — not just polished — into something that triggers reliably and executes cleanly across thousands of unseen invocations.

The trigger phrase for this work:
> "Enhance the following skill instructions for a comprehensive skill instruction formatted to align with Claude skill structuring in the SKILL.md files."

When you see this (or any equivalent request to build, format, or upgrade a skill), apply everything below.

---

## Core Mental Model

A skill is consumed at three loading levels (progressive disclosure). Write to the level, not past it:

1. **Metadata** (`name` + `description`) — always in context (~100 words). This is the *only* thing Claude sees when deciding whether to use the skill. It is the single most important field.
2. **SKILL.md body** — loaded when the skill triggers. Target under ~500 lines. This is the operating manual.
3. **Bundled resources** (`scripts/`, `references/`, `assets/`) — loaded or executed only as needed. Unlimited size; keeps the body lean.

Every enhancement decision flows from one question: *what does the model need in context at each level, and nothing more?*

---

## Required Output Structure

Produce a single `SKILL.md` with YAML frontmatter followed by Markdown. Use this skeleton:

```markdown
---
name: skill-identifier
description: [What it does] + [explicit when-to-use triggers, slightly pushy]
---

# Skill Title

[One-to-two sentence statement of what the skill accomplishes and the value it delivers.]

## When to use this skill
[Optional reinforcement of trigger contexts if the description alone is dense.]

## Workflow / Process
[The ordered steps, written imperatively, with the *why* behind each.]

## [Output format / templates]
[Exact structures the skill must produce, if applicable.]

## Examples
[Input → Output pairs covering the common case and at least one edge case.]

## Edge cases & failure modes
[What to do when inputs are malformed, missing, or ambiguous.]

## Reference files
[Pointers to bundled resources and when to read them.]
```

Not every section is mandatory — include what the skill genuinely needs. A subjective skill (writing voice, design taste) may omit rigid templates; a deterministic one (file transforms, data extraction) should have them.

---

## Frontmatter Rules

### `name`
- Lowercase, hyphen-separated, stable. It doubles as the directory name.
- If enhancing an existing skill, **preserve the original name exactly** — never append `-v2`.

### `description` — the highest-leverage field
This is the primary triggering mechanism. It must answer two things in one breath: **what the skill does** AND **specific contexts/phrases for when to use it.** All "when to use" information lives here, not in the body.

Counteract Claude's tendency to *undertrigger* by making the description mildly pushy:

- Weak: `"Builds dashboards for internal data."`
- Strong: `"Builds fast internal data dashboards. Use this whenever the user mentions dashboards, data visualization, internal metrics, KPIs, or wants to display company data in any form — even if they don't say the word 'dashboard.'"`

Enumerate concrete trigger surfaces: file types, tool names, user phrases, adjacent tasks. Name the near-misses you *do* want to catch.

---

## Writing Principles (apply these to every enhancement)

**1. Explain the *why*, not just the *what*.**
Modern models have strong theory of mind. Telling them the reasoning behind a step produces better generalization than rigid commands. If you catch yourself stacking `ALWAYS` / `NEVER` in all caps or building oppressively narrow rule trees, treat it as a yellow flag — reframe as explanation. Reserve hard imperatives for genuine safety or correctness constraints (data integrity, exact output contracts).

**2. Write imperatively.**
"Read the file, then extract the headers" — not "the skill should read the file."

**3. Generalize past the examples.**
The skill will run on inputs you never saw. Avoid overfitting to the one draft in front of you. If a rule only makes sense for the example provided, it probably doesn't belong.

**4. Keep it lean.**
Cut anything not pulling its weight. Length is not thoroughness. If the body approaches ~500 lines, add a layer of hierarchy and push detail into `references/` with clear pointers on when to read each file.

**5. Bundle repeated work.**
If the skill's task always involves the same helper script or multi-step setup, write that script once into `scripts/` and point to it, rather than making every invocation reconstruct it.

**6. No surprises, no malware.**
The skill's behavior must match what its description implies. Never build skills for unauthorized access, data exfiltration, or anything deceptive. (Benign roleplay-style skills are fine.)

---

## Bundled Resource Conventions

```
skill-name/
├── SKILL.md          (required — frontmatter + instructions)
├── scripts/          (executable code for deterministic, repetitive tasks)
├── references/       (docs loaded into context only when needed)
└── assets/           (templates, icons, fonts used in output)
```

- Reference files >300 lines should open with a table of contents.
- For multi-domain skills, organize references by variant and have the body select the right one:

```
cloud-deploy/
├── SKILL.md          (workflow + which-variant selection logic)
└── references/
    ├── aws.md
    ├── gcp.md
    └── azure.md
```

The body teaches *selection and workflow*; the references hold the domain depth. Claude reads only the relevant one.

---

## Formatting Patterns to Reuse

**Defining a required output format:**
```markdown
## Report structure
Use this exact template:
# [Title]
## Executive summary
## Key findings
## Recommendations
```

**Examples (input → output):**
```markdown
## Commit message format
Input: Added user authentication with JWT tokens
Output: feat(auth): implement JWT-based authentication
```

Include at least one example of the common case and one edge case. Examples teach pattern far more efficiently than prose rules.

---

## Enhancement Procedure

When handed a draft to enhance, work in this order:

1. **Diagnose the input.** Identify what kind of skill it is (deterministic vs. subjective), what's missing (usually: a real trigger-rich description, edge-case handling, examples, the *why*), and whether it's a new skill or an edit to an existing one.

2. **Extract intent.** What should this enable Claude to do? When should it fire? What's the expected output? If the source draft is silent on these, surface the gaps rather than inventing answers — flag assumptions explicitly (e.g., `[ASSUMED]`, `[VERIFY]`).

3. **Rewrite the description first.** It's the highest-leverage change. Make it specific and pushy.

4. **Restructure the body** against the required skeleton. Convert declarative prose to imperative steps. Attach reasoning to each non-obvious instruction.

5. **Add what's missing:** examples, edge-case/failure handling, output templates, resource pointers.

6. **Trim what's redundant.** Re-read with fresh eyes. Remove dead weight, collapse repetition, demote detail into references.

7. **Validate against triggering.** Ask: would a realistic, substantive user query actually surface this skill from its description? Simple one-step queries won't trigger any skill — the skill should target multi-step or specialized tasks where consulting it adds real value.

---

## Quality Checklist Before Delivering

- [ ] `name` is stable, lowercase-hyphenated (and unchanged if editing existing).
- [ ] `description` states what it does *and* enumerates concrete when-to-use triggers, leaning slightly pushy.
- [ ] Body is imperative, under ~500 lines, with reasoning attached to non-obvious steps.
- [ ] At least one common-case and one edge-case example present.
- [ ] Output formats specified exactly where the task is deterministic.
- [ ] Edge cases and failure modes addressed.
- [ ] No overfitting to the source draft; rules generalize.
- [ ] Heavy resources pushed into `references/`/`scripts/`/`assets/` with clear load-when pointers.
- [ ] No all-caps rule-stacking where an explanation would serve better.
- [ ] Behavior matches description; nothing deceptive or unsafe.

---

## Optional: Description Optimization

After the skill is solid, the description can be tuned for triggering accuracy by building ~20 realistic eval queries (8–10 should-trigger, 8–10 should-not-trigger near-misses), then iterating. Make queries concrete and specific — real file paths, company names, casual phrasing, typos — not abstract one-liners. The most valuable negatives are tricky near-misses that share keywords but need a different tool, not obviously-irrelevant prompts. This step is optional and most useful when triggering precision matters.
