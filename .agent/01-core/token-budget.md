---
id: core-token-budget
description: Supplemental context-budget and selective-loading guidance for AOS v8.1.
alwaysApply: false
globs: []
requires: [REF-AI-CONTRACT]
---

# Token Budget — AOS v8.1.0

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
1. Search before broad reading.
2. Prefer relevant line ranges/functions over whole-file reads.
3. Do not dump the repository into context.
4. Do not load a complete knowledge bundle by default.
5. Summarize durable progress into memory before a tool/session handoff.
6. When context pressure becomes material, preserve state and reduce loaded context rather than continuing blindly.
7. Never sacrifice correctness/security merely to hit a token target.

## Long Tasks & Context Management
- Context is a finite resource; quality degrades as it fills. Focus each session on one task; start a new session for unrelated work.
- For long or multi-session tasks, maintain a brief progress note in a designated file (e.g. `.agent/progress.md` — not committed to git) containing: objective, completed work, decisions and their reasons, next step, blockers. This lets a new session or a different model continue from where you left off.
- Use small commits as save points when commit policy allows.
- Summarize findings from exploration instead of pasting large files. Delegate broad exploration to a sub-agent if available, keeping the main context clean.
