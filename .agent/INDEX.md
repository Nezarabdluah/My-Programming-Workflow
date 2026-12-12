# INDEX.md — AOS v9.0.0 Resource Catalog

> Descriptive catalog only. Runtime authority is `01-core/boot-manifest.md`. Do not load this file at boot unless navigation requires it.

## 🔑 Entry Point & Sync
| File | Description |
|------|-------------|
| `../bootstrap.sh` / `../bootstrap.ps1` | Public zero-setup launchers: temporary download → governed bootstrap → cleanup |
| `01-core/boot-manifest.md` | Canonical runtime contract: boot, routing, budget, governance, handoff |
| `aos.py` | Unified zero-dependency CLI (`start|gate|hydrate|diff-check|check|archive|sync|map|doctor|record-mistake|checkpoint|verify|mcp`) |
| `bootstrap.py` | Governed bootstrap engine used by the public launchers: preflight → safe install/upgrade → discovery → initialization → portable verification |
| `install.py` | Advanced/internal safe installer used by bootstrap; supports write-free preflight, state-preserving upgrades, and excludes raw 202KB archive by default |
| `start.py` | Boot prompt helper with cross-platform clipboard; `--check` runs full `governance/verify.py` |
| `VERSION` | Version number, last sync date, and source path |

## 01-core/ — Core (boot manifest canonical; others on demand)
| File | Description |
|------|-------------|
| `operating-contract.md` | Supplemental v8 policy: architecture neutrality, selective context, evidence, proportionality |
| `session-prompt.md` | Deprecated compatibility shim that redirects older integrations to boot-manifest |
| `task-classification.md` | 🟢/🟡/🔴 classification indicators, keywords, scope, and the Zero-Trust escalation rule |
| `token-budget.md` | Supplemental selective-loading guidance; boot limits are defined by boot-manifest/governance |
| `collaboration-rules.md` | Multi-role engineering protocol: Six Pillars, model-neutral 5-Role Matrix, Engineering Candor, Institutional Regression Loop, Safety Guardrails |
| `context-map.json` | Executable v2 capability→resource map (16 capabilities, priorities, line budgets, risk→capability derivation) |
| `context_broker.py` | Deterministic resolver + budgeted Context Hydrator (`--hydrate`, `--brief`) with anchor extraction & deduplication |
| `approval-policy.json` | Executable hard-stop/provenance approval policy |
| `approval-registry.json` | Verified ADR/pattern provenance registry with capability/risk scope |
| `approval_engine.py` | Deterministic approval evaluator with explicit execution modes |
| `task_contract.py` | Machine validation for Task Contract schema/risk/provenance fields |
| `execution_gate.py` | Unified pre-execution decision: validation → approval → hydrated context → checks |
| `diff_gate.py` | Layer 2 Diff Gate: scope drift, undeclared risks, OWASP ASI06 governance guard, A03 dependency alerts, secret scanner |
| `evidence_recorder.py` | Runs named checks with timeout/git HEAD/changed files/stderr tail, derives PASS/FAIL, archives SHA-256 Evidence History |
| `adapter_sync.py` | Single source of truth for syncing all 8 AI tool adapters and Claude hooks with zero drift |
| `mcp_server.py` | Zero-dependency stdio JSON-RPC 2.0 MCP server exposing 7 AOS tools |
| `doctor.py` | Self-diagnostics: detects adapter drift, Init Fossilization, unwired constitutions, and missing hooks |
| `codebase_mapper.py` | Deterministic codebase structure & entry-point mapper |
| `memory_manager.py` | Living Memory manager: 3/3 mistake auto-escalation, >30d pruning, merge-safe checkpoints |
| `core_loader.py` | Cached core loader & Git branch/worktree-aware contract/evidence path resolver |
| `wiring-registry.md` | Human-readable capability/resource catalog mirroring the executable map |

## profiles/ + task-contracts/ — Sprint 2 execution contracts
| Path | Description |
|------|-------------|
| `profiles/project.json` | Project type, Technology Profiles, commands, and project-specific area→capability rules |
| `profiles/technology/*.json` | Optional stack/architecture-specific capabilities and constraints |
| `task-contracts/current.json` | Current non-trivial task classification, capabilities, approval, and verification |

## evidence/ — Execution Evidence
| Path | Description |
|------|-------------|
| `evidence/README.md` | Evidence Bundle semantics and generation rules |
| `evidence/current.json` | Generated active-task evidence; intentionally gitignored |
| `evidence/history/` | Generated tamper-evident archives; uploaded as CI artifacts, not committed |

## 📐 02-rules/ — Specialized Rules (broker-selected, ONE at a time)
| File | Description |
|------|-------------|
| `architecture-and-design.md` | Clean Architecture dependency rule, DDD (Aggregates, Value Objects, Events), SOLID review checklist |
| `database-performance.md` | Query design, pagination, N+1 prevention, SARGability, indexing, document DBs, resource disposal |
| `security-checklist.md` | JWT/session security, IDOR defense, injection & XSS prevention, boundary validation |
| `testing-and-quality.md` | Test strategy (behavior over implementation), structured logging, tracing, resilience, pre-delivery checklist |
| `network-and-api.md` | Payload optimization, chunky-vs-chatty, evidence-based diagnosis, API design best practices |
| `vertical-slice-governance.md` | Optional full-stack-web coverage guidance; activate only by project/profile |

## 🔄 03-workflows/ — Workflows (Markdown-driven)
| File | Description |
|------|-------------|
| `init-project.md` | Manual/fallback initialization workflow for recovery or `NEEDS_REVIEW`; normal users start with `bootstrap.py` |
| `start-session.md` | Session start protocol: context continuity and version sync |
| `end-session.md` | Session end protocol: memory save, **governance enforcement gate (pre-Done)**, and handoff summary export |
| `requirements-analysis.md` | Requirements analysis and SDD spec drafting (Draft → Clarify → Approved) with user stories — supports **Given/When/Then and EARS** notation |
| `create-backend-module.md` | Full backend module guide (Domain → Application → Infrastructure → API → Tests) |
| `create-frontend-module.md` | Frontend component/screen guide and independence rules |
| `debug-common-errors.md` | Evidence-first error diagnosis with root-cause search and common error patterns |
| `improve-user-experience.md` | UI/UX review workflow + optional 8-principle Product & UX Craftsmanship Annex (UI projects only) |
| `multi-role-delivery.md` | Stack-agnostic, model-neutral 7-step delivery lifecycle & Independent Auditor Gate (`P0/P1/P2`, single-writer-per-file, rollback checkpoints) |
| `knowledge-bootstrapping.md` | Knowledge exploitation for existing projects: codebase map, test automation, DevOps hooks |
| `qa-strategy.md` | **QA strategy**: test pyramid, strategy selection by classification, test plan template, quality gate criteria |
| `production-readiness.md` | **PRR scorecard**: 10-dimension production readiness assessment with graduated scoring |

### Sub-workflows (coordinator + step files — load ONE step at a time):
| Directory | Description |
|-----------|-------------|
| `master-pipeline/` | **⭐ Master Pipeline (Path D)**: coordinator + stages 0-8 (Intake → Requirements → Architecture → Threat Model → Implementation → Testing → PRR → Deployment → Post-Launch) with YAML decision gates, hard stop-gate tags, DoD ladder by classification (🟢 mini / 🟡 1,4,5 / 🔴 all 0-8) |
| `mobile-qa/` | Mobile QA: coordinator + steps 1-3, 7 (environment discovery, build verification, scenario execution, evidence report) |
| `security-gate/` | Security gate: coordinator + steps 1-7 (threat model, dependency check, secret scan, access review, code review, test verification, gate report) |

## 🧠 04-memory/ — Cumulative Contextual Memory
| File | Description |
|------|-------------|
| `project-context.md` | Last project state, session state, critical alerts |
| `learned-mistakes.md` | Active mistakes log (max 20, newest on top) |
| `active-tasks.md` | Active/pending tasks with SDD states |
| `decisions.md` | Architectural decision log (ADRs) |
| `project-knowledge.md` | Discovered code patterns and project conventions |
| `codebase-map.md` | Discovered file/structure map |
| `mistakes-archive.md` | Historical/archived mistakes |

## 📚 05-references/ — References (Grep-Only, never read in full)
| File/Directory | Description |
|----------------|-------------|
| `engineering-rules-catalog-REF.md` | The 34 `[REF-*]` directives in 8 categories (ARCH×7, DB×7, SEC×5, NET×5, TEST×2, OBS×2, RES×1, AI×1) |
| `books/00-master-index.md` | Lifecycle resource index; candidate resources by stage, selectively loaded under ADR-007 |
| `books/constitutions/` | **10 stack-agnostic constitution files** distilling 114/114 engineering book lessons (arch, ddd, security, perf, resilience, integration, refactoring-legacy, testing-qa, devops-sre, agent-reasoning) |
| `books/knowledge-traceability.json` | 1:1 traceability ledger proving all 114 lessons (`L001`..`L114`) are distilled with zero loss |
| `books/engineering-books-16-distilled.txt` | 16 distilled books (source archive — kept in source repo, excluded from default consumer installs) |
| `prompts/` | Ready-made optimized prompts: `backend-prompts.md`, `frontend-prompts.md`, `debugging-prompts.md` |
| `qa-testing/qa-testing-strategy-and-automation.md` | QA strategy + automation (11 `[QA-*]` anchors) |
| `devops-ops/devops-enterprise-and-production-readiness.md` | DevOps + security + performance + monitoring (18 `[OPS-*]` anchors) |

## 📦 06-templates/ — Universal Templates (Stack-Agnostic)
| File | Description |
|------|-------------|
| `entity-patterns.md` | Universal entity/model patterns, layered architecture flow, frontend component patterns |
| `coding-standards.md` | SOLID, DDD, encapsulation, async, caching, error handling, testing standards |
| `pre-commit-template.yaml` | Pre-commit hooks template: gitleaks + hygiene + stack-specific formatting |
| `github-security-gate.yml` | GitHub Actions CI/CD security workflow template |
| `pull_request_template.md` | PR template with security gate attestation |

## 🛡️ hooks/ — Deterministic Runtime Tool Hooks
| File | Description |
|------|-------------|
| `pre_tool_guard.py` | Blocks `.env`/secret file access and destructive shell commands before execution |
| `stop_gate.py` | Verifies Diff Gate + Evidence status before allowing task completion |

## 🏛️ adr/ — Architecture Decision Records
| File | Description |
|------|-------------|
| `adr-template.md` | ADR template (context, decision, rejected alternatives, consequences) |
| `system-decisions.md` | Bundled runtime ADRs (ADR-006 through ADR-018) |

## ⚙️ governance/ — Deterministic Enforcement (Python)
| File | Description |
|------|-------------|
| `runner.py` | Core governance runner (58 checks) |
| `verify.py` | Full verification entry point: governance + mutation checks |
| `test_memory.py`, `test_rules.py`, `test_state.py`, `test_context.py`, `test_execution.py`, `test_v9_harness.py` | Governance test suite including Golden Routing Evals |
| `test_mutations.py` | Mutation suite (42 mutations) proving governance checks can fail |
