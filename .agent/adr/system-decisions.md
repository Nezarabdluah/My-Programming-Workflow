# AOS Runtime System Decisions

> Bundled runtime decisions required by executable AOS policy. Project-specific ADRs belong in `.agent/04-memory/decisions.md`.

## ADR-006: Vertical Slice is profile-scoped
**Status**: Approved
**Context:** A universal seven-layer web slice made Core architecture-specific.
**Decision:** Keep Vertical Slice guidance optional and activate it only through project/technology profile evidence.
**Consequences:** Core remains architecture-neutral while full-stack projects can opt into the guidance.

## ADR-007: References and knowledge load on demand
**Status**: Approved
**Context:** Preloading all references inflated context and duplicated policy.
**Decision:** Load only task-relevant rules/references selected by executable routing.
**Consequences:** Lower context cost, less drift, and clearer evidence of what informed a task.

## ADR-008: Deterministic Context Broker
**Status**: Approved
**Context:** Manual resource selection was not reliably auditable.
**Decision:** Resolve task capabilities against Project/Technology Profiles and the executable Context Map.
**Consequences:** Context selection is deterministic, profile-gated, and machine-testable.


## ADR-009: Policy-based approvals and executable evidence
**Status**: Approved
**Context:** Free-text approval and prose-only verification are not deterministic enough for governed execution.
**Decision:** Use structured approval provenance plus executable Evidence Bundle semantics with PASS/FAIL derived from process exit code.
**Consequences:** Approval and verification are auditable, machine-testable, and portable across consumer projects.

## ADR-017: AOS v9.0 Harness — 114-Lesson Distillation, Context Hydration, Diff Gate, Runtime Hooks & Zero-Dep MCP
**Status**: Approved
**Context:** Earlier versions left 95 of 114 engineering book lessons unextracted inside a 202KB raw transcript, returned resource paths without budgeted hydration, lacked post-edit git diff enforcement and pre-tool runtime hooks, and duplicated adapter instructions across AI IDEs.
**Decision:** Distill 100% of all 114 lessons into 10 stack-agnostic constitutions backed by a 1:1 traceability ledger (`knowledge-traceability.json`), upgrade Context Broker with budgeted anchor hydration (`--hydrate`/`--brief`), add Layer 2 deterministic enforcement (`diff_gate.py`, `pre_tool_guard.py`, `stop_gate.py`, OWASP 2025 + Agentic ASI01–ASI10 guardrails), unify tooling under `aos.py` + a zero-dependency stdio JSON-RPC 2.0 MCP server (`mcp_server.py`), and sync all 8 IDE adapters from a single generator (`adapter_sync.py`) while excluding the raw 202KB transcript from default consumer installs.
**Consequences:** Zero lesson loss, bounded token usage, deterministic post-edit and pre-tool safety, zero adapter drift, and full backward compatibility for existing consumer projects.

## ADR-018: Universal Engineering Methodology, Model-Neutral 5-Role Separation & Priority-2 Hydration
**Status**: Approved
**Context:** High-reliability AI-assisted delivery requires explicit discipline beyond single-agent execution: benchmarking industry standards before adapting to local constraints, forensic root-cause diagnosis before code changes, engineering candor against sycophancy, strict Author ≠ Reviewer role separation with isolated QA verification, proactive context-health handoffs, and an institutional regression loop—all without coupling normative rules to any specific project or AI vendor/model name. Additionally, placing `agent-reasoning` at priority 3 risked budget starvation during sensitive multi-capability tasks.
**Decision:** Codify the Six Pillars, model-neutral 5-Role Matrix (abstract `Low`/`Medium`/`High` effort tiers), and Step & Proof Protocol in `collaboration-rules.md`; add the 7-step `multi-role-delivery.md` workflow with Live Status Log, single-writer worktree safety, `--ff-only` merge discipline, `P0/P1/P2` Independent Auditor Gate, and `pre-release-*` rollback checkpoints; raise `agent-reasoning` to `priority: 2` in `context-map.json` so methodology rules never starve under sensitive-task hydration; keep the 8-principle Product & UX Craftsmanship guide strictly scoped as an optional UI annex in `improve-user-experience.md`; and enforce wiring, non-starvation, and model neutrality via `GOV-T57`, `GOV-T58`, `mut_t57`/`mut_t58`, and `doctor.py` Check #6.
**Consequences:** Normative `.agent/` rules stay 100% project-agnostic and vendor/model-neutral, Boot Context remains strictly ≤150 lines, governance expands to 58 checks (16 Golden Routing Evals) and 42/42 mutations, and sensitive tasks deterministically hydrate the multi-role audit workflow without budget starvation.

