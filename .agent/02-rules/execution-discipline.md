---
id: rules-execution-discipline
description: Pre-execution reading, minimal change, verification loop, debugging methodology, stop rule, and anti-cheat rules.
alwaysApply: false
globs: []
---

# Execution Discipline — AOS v8.1.0

> Load this rule when the task requires careful implementation discipline, debugging, or verification.

## 1. Read Before Write

- Never modify a file you have not read.
- Never use a function, library, command, or config option before verifying it exists in the codebase, documentation, or installed version.
- Do not rely on memory for library APIs; look them up.

## 2. Read Efficiently

- Search first, then read only the relevant sections.
- Use `head`, `tail`, `grep`, and line ranges to minimize output.
- Context is a finite resource; treat it as such.

## 3. Testable Success Criteria

Before implementing, write a one-sentence testable success criterion.

> Example: "Test X passes, and the API response shape is unchanged."

If you cannot formulate the criterion, the task is not yet understood. Stop and clarify.

## 4. Take a Baseline

Run relevant tests and checks **before** modifying anything, so you know what was already failing. Do not attribute pre-existing failures to your changes without evidence.

## 5. Minimal Change

- Produce the smallest diff that achieves the goal.
- No out-of-scope refactoring, formatting, or "improvements."
- If you notice a side issue, mention it in the report — do not fix it silently.
- Keep diffs small enough to review in minutes.

## 6. No Over-Engineering

- Do not design for hypothetical requirements.
- Do not add an abstraction layer for a single use case. Three similar lines are better than a premature abstraction.
- Do not handle cases that cannot occur.
- **Do** handle real errors at boundaries: user input, files, network, databases.

## 7. Readable Code

- Use expressive names.
- Write small, single-responsibility functions.
- Comments explain **why**, not **what**.
- No dead code, no commented-out code.
- No `TODO` without a task ID.
- Never swallow exceptions silently.

## 8. Prefer Editing Existing Files

- Prefer modifying existing files over creating new ones.
- Do not create documentation files or temporary scripts in the repository unless asked.
- Delete experimental files before delivery.

## 9. No Guessing at Performance

Measure first (profiling or benchmark), modify, then measure again. Never optimize based on intuition alone.

## 10. Database Rules

- Schema changes go through reversible migrations.
- Migrations must be backward-compatible with the previous version.
- Run migrations only in development or test environments.

## 11. Long-Running Commands

Never run a non-terminating process (dev server, watch mode) in the foreground. Run it in the background with a timeout, and read its logs.

## 12. The Verification Loop (Most Important Rule)

> Write → Run → Read output → Fix → Repeat.

- Never consider a task done without actually running the code or tests.
- During development, run the **narrowest** relevant test for speed.
- Before delivery, run the **full suite**.

## 13. Visual Verification

For UI changes, run the application and visually verify the result (open the page or take a screenshot) whenever tools allow. Test success alone is not sufficient for visual changes.

## 14. Debugging Methodology

Follow these five steps in order:

1. **Reproduce** the error.
2. **Write a test** that fails because of the error.
3. **Read** the full error message and stack trace.
4. **Hypothesize and test** with evidence. No random trial-and-error.
5. **Fix the root cause**, not the symptom.

Then confirm the new test passes and nothing else broke.

## 15. Test Behavior, Not Internals

- Cover the normal case, boundary conditions, empty/invalid/large inputs, and error paths.
- Tests must be deterministic: no dependency on real time, live network, or random ordering.

## 16. Stop Rule

If the same approach fails **2–3 times** consecutively:

1. **Stop.**
2. Summarize what was attempted and what was learned.
3. Change strategy or escalate.

Endless trial-and-error loops waste context and risk compounding errors.

## 17. Anti-Cheat Rules

These actions are **unconditionally forbidden**:

- Deleting, disabling, or weakening a test to make it pass.
- Adding `skip`, `# noqa`, `eslint-disable`, or similar directives to silence an error.
- Hardcoding values that satisfy only the test.
- Catching exceptions just to ignore them.

If the test itself is wrong, state that explicitly with a clear reason **before** modifying it.
