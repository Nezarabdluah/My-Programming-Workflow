# Multi-Role Delivery & Independent Audit Workflow (AOS v9.0.0)

> Stack-agnostic, model-neutral end-to-end delivery lifecycle implementing `Author ≠ Reviewer`, isolated atomic execution, and verified release checkpoints.
> Loaded on demand via Context Broker (`agent-reasoning` / `architecture` capabilities); never preloaded at boot.

---

## 1. Atomic Task Specification Contract

Every non-trivial task is defined in an isolated spec before implementation starts:
- **Objective & Value**: clear goal and *"what becomes easier, and for whom?"*
- **Allowed Files (Strict Allowlist)**: exact file paths the Implementer may modify — no edits outside this boundary.
- **Constraints & Guardrails**: security, backwards-compatibility, and performance bounds.
- **Required Tests**: new unit/integration tests plus regression tests for any discovered defect.
- **Exact Verification Commands**: named checks or exact build/lint/test commands whose real outputs prove completion.

---

## 2. Live Status Log Discipline

- Maintain a single live checkpoint (in `04-memory/active-tasks.md` / `project-context.md` or project task log) updated **before starting** and **immediately after each step** with hard evidence (test counts, commit SHAs, and the exact next step).
- **Rule: "Unrecorded equals undone."** Every incoming session reconciles recorded state against `git status` and `git log` before acting.

---

## 3. Seven-Step Engineering Lifecycle

1. **Exploration, Global Benchmarking & Forensic Diagnosis (`Architect / Manager`, High Effort)**
   - Capture the requirement or field defect with concrete artifacts (repro steps, logs, real files).
   - Inspect actual code deeply and benchmark against proven global engineering practices to locate the true root cause — never patch symptoms.

2. **Brainstorming, Contextual Adaptation & Sign-Off (`Architect / Manager` + `Owner`)**
   - Evaluate alternatives with **Engineering Candor** (challenge risky, insecure, or bloated designs and propose concrete alternatives).
   - Adapt global best practices deliberately to the project's actual constraints.
   - Owner approves the direction; record architectural decisions as ADRs.

3. **Decomposition & Module Branch Setup (`Architect / Manager`, High Effort)**
   - Cut a dedicated module branch from `main` (never commit directly to `main`).
   - Split work into ordered, atomic tasks with explicit file allowlists — always including a final dedicated **Independent Audit** task.
   - Prepare a concise, model-neutral kickoff prompt for each task specifying only **Role + Reasoning Effort Tier (`Low` / `Medium` / `High`) + Spec Reference**.

4. **Isolated Execution (`Implementer`, Medium or High Effort)**
   - Run in a fresh isolated session on `task/Txx-*` (or parallel `git worktree` checkouts with strict **single-writer-per-file** isolation — zero overlapping file paths).
   - Implement the spec verbatim within allowed files only, write tests (including regression tests for fixed bugs), run real verification commands, create one clean commit, and return strictly `git diff --stat` plus verification results.

5. **Line-by-Line Engineering Review & Module Merge (`Architect / Manager`, High Effort)**
   - Review the entire diff line by line for security, logic, edge cases, and architectural fit.
   - Fix any defect and re-run verification — never skip tests or disable lint rules.
   - Fast-forward merge (`git merge --ff-only`) into the module branch, delete the task branch, and update the Live Status Log with commit SHA and evidence.

6. **Independent Auditor Gate (`Independent Auditor`, High Effort — Clean Session)**
   - Open a completely fresh session that wrote **zero lines** of the module (`Author ≠ Reviewer`).
   - Audit the full range `main..module/<name>` for security, architecture, and maintainability.
   - Classify all findings strictly by severity:
     - `P0` — Critical / blocker (security, data loss, broken core flow): must be fixed with a regression test before release.
     - `P1` — Important defect or reliability gap: resolve or obtain explicit Owner deferral.
     - `P2` — Polish / non-blocking improvement: log for follow-up.
   - Execute full local CI (secret scan, test suite, linter, production build, dependency/vulnerability check).
   - Verify live behavior on an **isolated QA / staging environment and database** — never test or migrate against production.

7. **Safe Release & Rollback Checkpoint (`Owner` Sign-Off Required)**
   - Create an immutable rollback tag (`pre-release-YYYY-MM-DD-<scope>`) before merging into `main`.
   - Merge into `main` only after all gates pass.
   - Never run `git push`, publish, or deploy without an explicit Owner command.
   - Update durable project memory and close out cleanly.
