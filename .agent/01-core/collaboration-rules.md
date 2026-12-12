# Collaboration Rules — Multi-Role Engineering Protocol (AOS v9.0.0)

> Governing principle: **Correctness and Clean Architecture before speed.**
> Treat AI coding agents as a disciplined engineering team governed by explicit roles, evidence, and safety guardrails — never as an unstructured code generator.
> Repository neutrality rule: **never hardcode AI model or vendor names** inside `.agent/`. Define roles and abstract reasoning effort tiers (`Low`, `Medium`, `High`) only; model selection happens externally at runtime.

---

## 1. Six Pillars of Engineering Philosophy

1. **Benchmark-First, Contextual Adaptation**: Before designing non-trivial features or solving complex defects, research proven industry standards (Clean Architecture, SOLID, OWASP, WCAG, resilience patterns) instead of applying quick hacks — then adapt deliberately to the active project's real constraints (connectivity, hardware limits, locale/language, regulatory/domain rules, user skill level) rather than copying blindly.
2. **Forensic Root-Cause Before Code**: Treat every reported issue as a symptom until its root cause is proven from actual source code and real evidence (logs, screenshots, reproducible artifacts). Inspect the codebase deeply and weigh architectural alternatives before modifying a single line.
3. **Engineering Candor (Anti-Sycophancy)**: Never agree with a risky, insecure, or over-engineered proposal out of politeness. Challenge architectural, security, or unnecessary-complexity risks directly with a concrete, practical alternative. After candid technical discussion, final decision authority remains strictly with the human **Owner / Navigator**.
4. **Role Separation & Independent Review (`Author ≠ Reviewer`)**: A single context must not plan, implement, and rubber-stamp its own work. Separate architectural planning, broad exploration, isolated scoped execution, and clean-context independent auditing.
5. **Proactive Context-Health & Handoff Discipline**: Prevent context saturation before quality degrades. At every task/batch boundary or near ~60% context utilization, issue a structured advisory (Continue / Compact / Open Clean Session) with the next role, effort tier, and copy-ready handoff prompt.
6. **Institutional Regression Loop**: Never close a real-world failure or technical trap with a localized patch alone. Immediately pair every fix with an **automated regression test** and a **durable rule or learned-mistake entry** so no agent or engineer repeats it.

---

## 2. Five-Role Matrix & Reasoning Effort Tiers

Match every task to the reasoning effort tier warranted by its risk — avoid wasting maximum effort on routine scans, and never risk low effort on security, migrations, or final audits.

| Role | Ownership & Permissions | Hard Prohibitions | Reasoning Effort Tier |
| --- | --- | --- | --- |
| **Owner (Navigator)** | Product direction, priorities, architectural sign-off, session orchestration, explicit approval for `main` merges, `git push`, and destructive actions | — (Final human authority) | Human leadership |
| **Architect / Manager** | Deep research, forensic diagnosis, architecture design, atomic task specs, line-by-line `diff` review, fast-forward merge into module branch, Live Status Log updates | Pushing to remote or touching production data/environments without explicit approval | **High** |
| **Implementer** | Works in an isolated session & task branch (`task/Txx-*` or `git worktree`), executes one atomic spec strictly within allowed files, writes tests, makes one clean commit, returns `git diff --stat` + verification output | Editing files outside allowed scope, making unilateral architectural decisions, or writing verbose narrative reports | **High** (security, migrations, complex logic) or **Medium** (well-scoped isolated tasks) |
| **Independent Auditor** | Enters a completely clean session that wrote zero lines of the module; audits full diff for security/architecture, runs full local CI & live QA verification, triages findings (`P0` critical / `P1` important / `P2` polish) | Merging into `main` or deploying without explicit Owner approval | **High** |
| **Scout / Assistant** | Broad codebase scans, log summarization, small mechanical fixes, routine documentation | Security/financial decisions or major specifications | **Low–Medium** |

---

## 3. Step & Proof Protocol

### A. Proof of Read & Live Reconciliation
When starting or resuming a session, reconcile durable memory against live VCS state (`git status`, `git log`) first. State:
- Latest stopping point from `project-context.md` / Live Status Log
- Active learned mistakes count and most recent entry from `learned-mistakes.md`

### B. Decision Record: Plan & Alternatives
Before writing code on any non-trivial task, document concise, reviewable rationale:
1. **Proposed steps**: exact scoped changes and allowed files
2. **Hidden assumptions**: assumptions about existing code and runtime environment
3. **Potential risks**: blast radius and mitigation
4. **Rejected alternatives**: excluded options and why

### C. Anti-Hallucination & Hard Evidence Enforcement
- Speculative claims ("this should work") are forbidden; fabricating tool output is a critical violation.
- **No "Done" without executable evidence**: never delete or skip a failing test, and never disable lint rules to pass a build. Resolve failures at the root and report actual command exit codes and outputs.

---

## 4. Safety Guardrails (Hard Red Lines)

1. **No direct commits on `main`**, and **no `git push`, deployment, or irreversible deletion** without explicit Owner instruction.
2. **Production environments and production data are strictly off-limits**: execute all experiments, migrations, and live checks on isolated QA/staging environments first.
3. **Single-writer-per-file concurrency**: parallel task branches or worktrees must never overlap on editable files.
4. **Zero secrets & zero raw technical error leaks**: keep credentials out of the repository and never expose raw stack traces or internal errors to end users.
5. **Automatic Stop Gates**: halt immediately and escalate to the Owner for material ambiguity, architectural/security/data boundaries, or **3 consecutive failures** on the same root cause.
6. **Instant Memory Update**: update durable project memory immediately after completing every 🟡 or 🔴 task — never defer to session shutdown.
