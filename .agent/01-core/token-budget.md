---
id: core-token-budget
description: Supplemental context-budget and selective-loading guidance for AOS v8.
alwaysApply: false
globs: []
requires: [REF-AI-CONTRACT]
---

# Token Budget — AOS v9.0.0

> Canonical boot limits live in `01-core/boot-manifest.md` and are enforced by GOV-T11.

## Canonical Boot

Boot only:
- `01-core/boot-manifest.md`
- `04-memory/project-context.md`
- `04-memory/learned-mistakes.md`
- `04-memory/active-tasks.md`
- `VERSION`

During v8 convergence the canonical boot ceiling is 200 lines; final target is 150.

Do not preload:
- INDEX,
- operating-contract,
- workflows,
- rules,
- profiles,
- references.

## Task Expansion

Load only what the current task needs:
- one directly relevant rule file at a time,
- one workflow/stage at a time,
- project memory on demand,
- heavy references by search/grep only.

Suggested expansion budgets from the boot contract:
- 🟢 up to ~2K tokens when needed,
- 🟡 up to ~6K,
- 🔴 up to ~10K when justified.

These are budgets, not targets.

## Efficiency Rules
1. Search before broad reading: prefer `git diff` and targeted `grep` over loading whole large files into context.
2. Prefer relevant line ranges/functions over whole-file reads.
3. Delegate wide multi-axis codebase scans to read-only subagents that return concise summaries only.
4. Do not dump the repository or a complete knowledge bundle into context by default.
5. Resume sessions immediately from the Live Status Log (`active-tasks.md` / `project-context.md`) and `git log` rather than retelling history.
6. For UI projects, verify layout and spacing with programmatic/computed metrics whenever possible instead of stacking dozens of screenshots in context.
7. Never sacrifice correctness or security merely to hit a token target.

## Proactive Context-Health Advisory (~60% Rule)
At the end of every completed task/batch, or whenever estimated context usage approaches **~60%**, proactively emit a short structured advisory stating:
- **Recommended Action**: `Continue in current session` | `Compact / summarize context` | `Open a new clean session` (mandatory when switching from Implementer to Independent Auditor).
- **Next Role & Reasoning Effort Tier**: abstract role (`Architect / Manager`, `Implementer`, `Independent Auditor`, `Scout / Assistant`) and tier (`Low` / `Medium` / `High`) — never hardcode AI model names.
- **Ready-to-Copy Handoff Prompt**: concise starting prompt anchored to the Live Status Log and active task spec whenever a fresh session is recommended.

