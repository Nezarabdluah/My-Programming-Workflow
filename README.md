<p align="center">
  <h1 align="center">🤖 AOS — Agent Operating System</h1>
  <p align="center">
    <strong>v9.0.0</strong> · Governed execution harness for AI coding agents<br>
    Language-Agnostic · Framework-Agnostic · Editor-Agnostic · Zero-Dependency MCP
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-9.0.0-blue" alt="version">
  <img src="https://img.shields.io/badge/governance-58%20checks-brightgreen" alt="governance">
  <img src="https://img.shields.io/badge/mutations-42%2F42%20detected-brightgreen" alt="mutations">
  <img src="https://img.shields.io/badge/boot-%E2%89%A4150%20lines-success" alt="boot budget">
  <img src="https://img.shields.io/badge/constitutions-10%20%28114%2F114%20lessons%29-purple" alt="constitutions">
  <img src="https://img.shields.io/badge/evals-16%20golden%20scenarios-teal" alt="golden evals">
  <img src="https://img.shields.io/badge/MCP-zero--dep%20stdio-orange" alt="mcp">
</p>

<p align="center">
  <strong>Architecture · Security (OWASP 2025 + Agentic) · Testing · DevOps · UX · Performance · Memory · Diff Gate · Hooks · MCP · Governance</strong><br>
  <a href="CHANGELOG.md">Release Notes (CHANGELOG.md)</a> · <a href="#-quick-start--one-command">Quick Start</a> · <a href="#unified-cli--mcp-setup">CLI &amp; MCP Setup</a>
</p>

---

# ⚡ Quick Start — One Command

Open a terminal **inside your project** and paste one command.

**macOS / Linux:**

```bash
curl --proto '=https' --tlsv1.2 -LsSf https://raw.githubusercontent.com/Nezarabdluah/My-Programming-Workflow/main/bootstrap.sh | sh
```

**Windows PowerShell:**

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/Nezarabdluah/My-Programming-Workflow/main/bootstrap.ps1 | iex"
```

Requires Git and Python 3. AOS downloads to a temporary folder, bootstraps the current project, then removes the temporary copy.

When you see `READY`, open the project in your coding agent and give it a normal task:

```text
Add password reset to this project.
```

That is all. Internally AOS performs Preflight → Safe install/upgrade → Discovery → Profile → Memory → Task Contract → Verification. If it finds an unknown `.agent` or foreign agent instructions, it reports `BLOCKED before any write`; a recognized AOS installation receives a Safe upgrade that preserves project state. Weak project evidence returns `NEEDS_REVIEW` instead of guessed commands.

---
# What AOS gives you

AOS turns an AI coding agent from “a model that edits files” into a governed engineering worker with explicit context, risk, approval, verification, memory, and release discipline.

| Capability | What AOS provides | Where it lives |
|---|---|---|
| 🏗️ **Architecture** | ADRs, architecture review, DDD/Clean Architecture guidance when applicable, profile-scoped patterns | `.agent/04-memory/decisions.md`, `.agent/02-rules/` |
| 🔐 **Security** | Threat modeling, auth/authorization review, hard-stop risks, security gates, secret/dependency checks | `.agent/02-rules/security-checklist.md`, `.agent/03-workflows/security-gate/` |
| 🧪 **Testing & QA** | Unit/integration/E2E strategy, quality gates, mutation-tested governance | `.agent/03-workflows/qa-strategy.md`, `.agent/governance/` |
| 🚀 **DevOps & Deployment** | CI validation, production readiness, deployment, rollback, post-launch checks | `.agent/03-workflows/master-pipeline/` |
| 📈 **Reliability & Observability** | Resilience, health/readiness, logging/tracing, production-readiness review | `.agent/02-rules/testing-and-quality.md`, production-readiness workflow |
| ⚡ **Database & Performance** | Query/index guidance, bounded result handling, performance-aware access patterns | `.agent/02-rules/database-performance.md` |
| 🌐 **API & Network** | API contracts, payload design, latency/chatty-call review, versioning guidance | `.agent/02-rules/network-and-api.md` |
| 🎨 **Frontend & UX** | UX review, accessibility, responsive behavior, frontend workflow guidance | `.agent/03-workflows/create-frontend-module.md`, UX workflow |
| 📱 **Mobile QA** | Environment discovery, build verification, scenarios, evidence reporting | `.agent/03-workflows/mobile-qa/` |
| 🧠 **Memory & Learning** | Project context, decisions, 3/3 mistake auto-escalation, >30d pruning, merge-safe checkpoints | `.agent/04-memory/`, `memory_manager.py` |
| 🤖 **Autonomous Execution** | `AUTO_EXECUTE`, `HUMAN_APPROVED`, `HUMAN_REQUIRED` modes + unified `aos.py` CLI & MCP | Execution Gate + `aos.py` + `mcp_server.py` |
| 🎯 **Context Control** | Context Broker & Hydrator extracts exact anchors under hard line budgets | `context_broker.py`, `context-map.json` |
| 🧾 **Executable Evidence** | Diff Gate (`diff_gate.py`), runtime hooks, named checks, SHA-256 Evidence History | `diff_gate.py`, `evidence_recorder.py`, `.agent/hooks/` |
| 🛡️ **Governance** | 58 governance checks (incl. 16 Golden Routing Evals & model neutrality) + 42/42 mutation tests | `.agent/governance/` |
| 📚 **Engineering Knowledge** | 16 distilled books (114/114 lessons traced 1:1), 10 stack-agnostic constitutions, REF/OPS/QA catalogs | `.agent/05-references/`, `.agent/06-templates/` |

> **Important:** this README is the complete user-facing overview. It is **not** a second runtime authority. Executable truth remains in `boot-manifest.md`, Task Contract, Execution Gate, Context Map, Profiles, and Project Profile.

## Visual legend

🟦 **Input / Context** · 🟪 **Contract / Architecture** · 🟨 **Decision / Gate** · 🟩 **Verified / Safe path** · 🟥 **Stop / Failure** · 🛡️ **Governance** · 🧠 **Memory**

---

# How AOS works

```text
                         🟦 TASK
                            │
                            ▼
                   🟪 TASK CONTRACT
             scope · risk · capabilities
                            │
                            ▼
                  🟨 EXECUTION GATE
           ┌────────────────┼────────────────┐
           │                │                │
           ▼                ▼                ▼
     🟥 HUMAN         🟩 HUMAN          🟢 AUTO
       REQUIRED         APPROVED          EXECUTE
           │                │                │
           └──── stop ──────┘                │
                            └────────┬────────┘
                                     ▼
                           🟦 CONTEXT BROKER
                      loads only needed context
                                     │
                                     ▼
                         🟪 PROJECT + TECH PROFILES
                                     │
                                     ▼
                            🟩 IMPLEMENTATION
                                     │
                                     ▼
                           🟨 VERIFICATION CHECKS
                                     │
                                     ▼
                           🟦 EVIDENCE BUNDLE
                                     │
                                     ▼
                    🛡️ GOVERNANCE + MUTATIONS
                                     │
                                     ▼
                         🧠 DURABLE MEMORY
                                     │
                                     ▼
                                  ✅ DONE
```

The agent does not load everything. It declares the task, resolves approval, selects the smallest relevant context, executes, verifies, records evidence, and only then completes the task.

---

# What bootstrap does under the hood

You do **not** run these phases manually. The one bootstrap command orchestrates them for you.

```text
🔎 1. PREFLIGHT
      │
      ▼
📦 2. SAFE INSTALL / UPGRADE
      │
      ▼
🧠 3. DISCOVER PROJECT
      │
      ▼
🧩 4. CREATE / PRESERVE PROJECT STATE
      │
      ▼
🛡️ 5. VERIFY PORTABLE AOS RUNTIME
      │
      ▼
🟩 READY
      │
      ▼
📝 GIVE THE AGENT A NORMAL TASK
      │
      ▼
🚦 EXECUTION GATE
      │
      ▼
🎯 CONTEXT BROKER
      │
      ▼
🛠️ IMPLEMENT
      │
      ▼
🧪 TEST + EVIDENCE
      │
      ▼
✅ DONE
```

### Preflight

Before writing anything, AOS checks for:

- an existing `.agent`,
- `AGENTS.md`,
- `CLAUDE.md`,
- `.cursorrules`,
- GitHub Copilot instructions.

Unknown/foreign agent infrastructure causes `BLOCKED` and **zero AOS writes**.

### Safe install or upgrade

For a fresh project, bootstrap installs only the reusable runtime.

For a recognized existing AOS project, bootstrap upgrades managed runtime files while preserving:

- `.agent/04-memory/`,
- `.agent/profiles/project.json`,
- `.agent/task-contracts/`,
- `.agent/evidence/current.json`,
- `.agent/evidence/history/`.

AOS-managed root adapters are backed up before refresh.

### Project discovery

Bootstrap detects only facts supported by files that actually exist, including common Node/TypeScript, .NET, Python, Go, Rust, Flutter/Dart, Maven, and Gradle markers, and activates matching Technology Profiles automatically.

It can register proven build/test/lint commands in the Project Profile. If stack evidence is weak, bootstrap returns `NEEDS_REVIEW` instead of inventing a stack.

### Target-specific initialization

Bootstrap creates clean project-owned state:

- Project Profile,
- baseline Task Contract,
- project context,
- active task state,
- learned mistakes file,
- project decisions,
- project knowledge,
- codebase map.

Source-project Memory and approvals are never copied into a fresh consumer project.

### Portable verification

Bootstrap runs AOS verification inside the target project itself. AOS-source-only README/release checks are skipped there, while portable runtime, context, approval, memory, and evidence checks still run.

After `READY`, normal task execution uses:

| Mode | Meaning |
|---|---|
| 🟢 `AUTO_EXECUTE` | Verified policy/ADR/pattern covers the task |
| 🟡 `HUMAN_APPROVED` | Explicit Navigator approval covers the task |
| 🔴 `HUMAN_REQUIRED` | Stop before implementation |

---

# Engineering lifecycle

For full lifecycle work AOS provides nine stages:

```text
🟦 INTAKE
   │
   ▼
🟪 REQUIREMENTS
   │
   ▼
🏗️ ARCHITECTURE
   │
   ▼
🔐 THREAT MODEL
   │
   ▼
🛠️ IMPLEMENTATION
   │
   ▼
🧪 TESTING
   │
   ▼
📈 PRODUCTION READINESS
   │
   ▼
🚀 DEPLOYMENT
   │
   ▼
📡 POST-LAUNCH
```

| Stage | Typical focus |
|---|---|
| **0 — Intake** | Scope, classification, risks, affected areas |
| **1 — Requirements** | Acceptance criteria, ambiguity removal, SDD |
| **2 — Architecture** | Boundaries, decisions, ADRs, trade-offs |
| **3 — Threat Model** | Security boundaries, abuse cases, data risk |
| **4 — Implementation** | Existing project patterns + selected rules |
| **5 — Testing** | Unit/integration/E2E/static/security checks as applicable |
| **6 — Production Readiness** | Reliability, observability, recovery, operations |
| **7 — Deployment** | Rollout, rollback, smoke checks |
| **8 — Post-Launch** | Health, incidents, DORA/user impact, retrospective |

Pipeline depth is proportional to task risk. AOS does not force every task through every stage.

---

# Capability map

```text
                           🤖 AOS v9
                              │
       ┌──────────────────────┼──────────────────────┐
       │                      │                      │
       ▼                      ▼                      ▼
 🟦 ENGINEERING          🔐 SECURITY            🧪 QUALITY
 Architecture            OWASP 2025 + Agentic    16 Golden Evals
 DDD / Clean Arch        Pre-Tool Hooks          Unit / Integration
 Refactoring / Legacy    Diff Gate + ASI06       E2E / QA Detective
 DB / API / Perf         Secrets & Deps          Mobile QA
       │                      │                      │
       └──────────────┬───────┴──────────┬───────────┘
                      │                  │
                      ▼                  ▼
               🚀 OPERATIONS        🧠 INTELLIGENCE
               CI / DevOps / SRE     Context Hydrator
               Unified CLI (aos.py)  6 Tech Profiles
               Zero-Dep MCP Server   114/114 Lessons
               Doctor & Adapter Sync 10 Constitutions
                      │                  │
                      └─────────┬────────┘
                                ▼
                           🛡️ CONTROL
                         Execution Gate
                      Approval Provenance
                       Evidence History
                     Living Merge-Safe Memory
```

---

# Core runtime

| File | Role |
|---|---|
| `.agent/aos.py` | Unified zero-dependency CLI (`start`, `gate`, `hydrate`, `diff-check`, `check`, `archive`, `sync`, `map`, `doctor`, `verify`, `mcp`) |
| `.agent/01-core/boot-manifest.md` | Canonical runtime contract |
| `.agent/01-core/task_contract.py` | Validates structured task contracts |
| `.agent/01-core/execution_gate.py` | Unified pre-execution decision + hydrated Mission Brief (`--brief`) |
| `.agent/01-core/approval_engine.py` | Approval provenance + hard-stop policy |
| `.agent/01-core/approval-policy.json` | Executable approval rules |
| `.agent/01-core/approval-registry.json` | Verified ADR/pattern approval sources |
| `.agent/01-core/context_broker.py` | Deterministic context resolver + budgeted anchor hydrator (`--hydrate`) |
| `.agent/01-core/context-map.json` | Executable v2 capability → resource map (16 capabilities, priorities, budgets) |
| `.agent/01-core/diff_gate.py` | Post-edit Layer 2 guard: scope drift, undeclared risks, OWASP ASI06, secrets, A03 deps |
| `.agent/01-core/evidence_recorder.py` | Runs named checks with timeout/git HEAD/stderr tail + SHA-256 Evidence History |
| `.agent/01-core/adapter_sync.py` | Single-source generator syncing all 8 IDE adapters & Claude hooks with zero drift |
| `.agent/01-core/mcp_server.py` | Zero-dependency stdio JSON-RPC 2.0 MCP server exposing 7 native AOS tools |
| `.agent/01-core/doctor.py` | Self-diagnostics detecting adapter drift, Init Fossilization, and unwired assets |
| `.agent/01-core/memory_manager.py` | Living memory: 3/3 mistake auto-escalation, >30d pruning, merge-safe checkpoints |
| `.agent/hooks/pre_tool_guard.py` | Deterministic pre-tool hook blocking `.env`/secrets & destructive shell commands |
| `.agent/hooks/stop_gate.py` | Deterministic completion hook enforcing Diff Gate + Evidence readiness |
| `.agent/profiles/project.json` | Project-specific stack, commands, affected-area routing |
| `.agent/profiles/technology/` | 6 optional Technology Profiles (`full-stack-web`, `node-typescript`, `dotnet-angular`, `python-backend`, `mobile-app`, `go-rust`) |

## Unified CLI & MCP Setup

Run every AOS operation through a single zero-dependency CLI:

```bash
python .agent/aos.py start             # Print canonical boot prompt (--copy to clipboard)
python .agent/aos.py gate --brief      # Evaluate Execution Gate & print budgeted Mission Brief
python .agent/aos.py hydrate           # Render deduplicated context brief under line cap
python .agent/aos.py diff-check        # Enforce scope, sensitive paths, OWASP ASI06 & secret scan
python .agent/aos.py check <name>      # Run named Project Profile check & record evidence
python .agent/aos.py archive           # Archive current Evidence Bundle with SHA-256 hash
python .agent/aos.py sync --check      # Verify all 8 AI tool adapters & Claude hooks (zero drift)
python .agent/aos.py doctor            # Run self-diagnostics (drift, wiring, Init Fossilization)
python .agent/aos.py map --write       # Refresh auto-indexed codebase map
python .agent/aos.py verify            # Run all 58 governance checks, 42 mutations & 16 evals
python .agent/aos.py mcp               # Start local zero-dependency stdio MCP server
```

### Connect AOS MCP to Claude Code, Cursor, or Windsurf

Register AOS as a local stdio MCP server to expose all 7 native tools (`aos_boot`, `aos_gate`, `aos_diff_gate`, `aos_verify`, `aos_search_knowledge`, `aos_record_mistake`, `aos_doctor`) with zero external packages:

```json
{
  "mcpServers": {
    "aos": {
      "command": "python3",
      "args": [".agent/aos.py", "mcp"]
    }
  }
}
```

> On Windows, replace `"python3"` with `"python"`. See [CHANGELOG.md](CHANGELOG.md) for the full `v9.0.0` release notes.

---

# Task Contract

A non-trivial task records its execution contract in:

`.agent/task-contracts/current.json`

Typical fields:

```json
{
  "task_id": "T000",
  "classification": "medium",
  "capabilities": ["testing"],
  "affected_areas": ["src/feature"],
  "risk": {
    "security_boundary": false,
    "data_migration": false
  },
  "approval": {
    "status": "approved",
    "provenance": "approved_pattern",
    "reference": "pattern-id"
  },
  "verification": ["build", "test"]
}
```

Unknown risks, invalid provenance, invalid affected areas, and missing named checks are rejected by executable validation.

---

# Context Broker

Context selection comes from three sources:

```text
Explicit capabilities
       +
Risk-derived capabilities
       +
Affected-area-derived capabilities
       ↓
Context Broker
       ↓
Minimal relevant resources
```

Examples:

| Input | Derived context |
|---|---|
| `security_boundary=true` | Security + Testing |
| `data_migration=true` | Database + Testing |
| `production_change=true` | Production Readiness + Deployment + Testing |
| `.github/workflows/**` | Deployment + Testing |

Technology-specific guidance loads only when its Technology Profile is active.

---

# Security model

AOS treats security as an engineering boundary, not a final checklist.

It can route tasks into:

- threat modeling,
- auth/authz review,
- IDOR/access-control analysis,
- injection/XSS input boundaries,
- secret scanning,
- dependency checks,
- security-focused code review,
- test verification,
- security gate reporting.

Hard-stop risks such as destructive changes, security boundaries, data migrations, production changes, or breaking contracts cannot silently self-approve.

---

# Testing, QA & evidence

AOS separates **claims** from **evidence**.

Named verification commands come from the Project Profile and run through:

```bash
python .agent/01-core/evidence_recorder.py --check governance_compile
python .agent/01-core/evidence_recorder.py --check governance_verify
```

Rules:

- arbitrary undeclared commands are rejected,
- commands run shell-free,
- PASS/FAIL is derived from exit code,
- current evidence is stored in `.agent/evidence/current.json`,
- completed evidence can be archived with SHA-256 integrity,
- CI can upload Evidence History,
- tampering with archived evidence is detected.

```text
🟦 NAMED CHECK
      │
      ▼
⚙️ EXECUTE PROCESS
      │
      ▼
   EXIT CODE
   ┌────┴────┐
   │         │
   ▼         ▼
🟩 0       🟥 NON-ZERO
 PASS        FAIL
   │         │
   └────┬────┘
        ▼
🧾 EVIDENCE BUNDLE
        │
        ▼
🔒 SHA-256 HISTORY
        │
        ▼
🛡️ GOVERNANCE
```

---

# DevOps, production & release discipline

AOS includes workflows for:

- CI verification,
- production readiness,
- deployment strategy,
- rollback planning,
- smoke checks,
- observability/readiness,
- post-launch monitoring,
- evidence artifacts,
- release version consistency.

For AOS itself, GitHub Actions verifies pull requests and `main`, and release consistency is protected by governance.

---

# Memory that learns without becoming stale

Canonical SDD lifecycle:

```text
Draft → Clarify → Approved → Planning → Ready → Executing → Validating → Done
```

Memory files:

| File | Purpose |
|---|---|
| `project-context.md` | Durable current engineering state |
| `active-tasks.md` | Current task + ordered SDD state |
| `learned-mistakes.md` | Active lessons that should not repeat |
| `decisions.md` | ADR log |
| `project-knowledge.md` | Verified durable project patterns |
| `codebase-map.md` | Discovered project structure |

Boot Memory is merge-safe: current branch, PR status, mergeability, and queued CI are queried live instead of being persisted as durable truth.

---

# Knowledge system

AOS includes:

- **16 distilled engineering books (114/114 lessons traced 1:1)** via `knowledge-traceability.json`
- **10 stack-agnostic constitutions** (`arch`, `ddd`, `security`, `perf`, `resilience`, `integration`, `refactoring-legacy`, `testing-qa`, `devops-sre`, `agent-reasoning`)
- REF / OPS / QA catalogs
- specialized rules, workflows, templates, and prompts

Knowledge is **hydrated on demand under hard line budgets**, not pasted as a giant prompt, and the 202KB raw book transcript is kept in the AOS source repo while excluded from default consumer installs.

```text
Task Contract
  ↓
Execution Gate
  ↓
Context Broker + Hydrator (budgeted, deduplicated)
  ↓
only the relevant constitutions / rules / workflow / reference anchors
```

This keeps context focused while retaining 100% of deep engineering knowledge.

---

# Governance strength

Full verification:

```bash
python .agent/aos.py verify
# or directly: python .agent/governance/verify.py
```

Current v9.0.0 baseline:

- **58 governance checks** (including **16 Golden Routing Eval scenarios**, methodology hydration non-starvation & model-neutrality enforcement)
- **42/42 mutation violations detected**
- **Boot Context hard gate: ≤150 lines**
- **114/114 book lessons** verified 1:1 against 10 wired constitutions
- **Model-neutral 5-Role delivery workflow** (`collaboration-rules.md`, `multi-role-delivery.md`) with Author ≠ Reviewer independent audit & Doctor Check #6
- **Diff Gate & Pre-Tool Hooks** verified (scope drift, OWASP ASI06, secret leaks, destructive commands)
- **8 managed AI tool adapters** verified synced with zero drift (`aos.py sync --check`)
- **Zero-dependency MCP server** protocol verified (`initialize`, `tools/list`, `tools/call`)
- Evidence Bundle + SHA-256 Evidence History verified
- sanitized installation & consumer archive exclusion behaviorally tested

Mutation tests deliberately break the operating system and prove the relevant governance check catches the violation.

---

# Project structure

```text
.agent/
├── aos.py                    # unified zero-dependency CLI
├── start.py                  # cross-platform boot helper
├── install.py                # safe consumer installer (excludes raw archive by default)
├── bootstrap.py              # one-command bootstrap orchestrator
├── 01-core/                  # gate, approval, hydrator, diff-gate, evidence, MCP, doctor, memory
├── 02-rules/                 # architecture/security/DB/API/testing rules
├── 03-workflows/             # features, QA, security, pipeline, deployment
│   ├── master-pipeline/
│   ├── mobile-qa/
│   └── security-gate/
├── 04-memory/                # context, ADRs, mistakes, project knowledge
├── 05-references/            # 10 constitutions, 114-lesson ledger, REF/OPS/QA catalogs
├── 06-templates/             # engineering templates
├── hooks/                    # pre_tool_guard.py, stop_gate.py
├── profiles/
│   ├── project.json
│   └── technology/           # 6 stack-specific Technology Profiles
├── task-contracts/
│   └── current.json
├── evidence/
│   ├── README.md
│   └── history/
└── governance/
    ├── runner.py
    ├── verify.py
    ├── test_state.py
    ├── test_rules.py
    ├── test_memory.py
    ├── test_context.py
    ├── test_execution.py
    ├── test_v9_harness.py
    └── test_mutations.py
```

---

# Source of truth

README tells you **what AOS is, what it can do, and how to use it**.

Executable authority remains here:

| Question | Source of truth |
|---|---|
| How should the agent operate? | `boot-manifest.md` |
| What is this task? | `task-contracts/current.json` |
| May the agent proceed? | `execution_gate.py` + approval policy/registry |
| What context should load? | `context-map.json` + Context Broker |
| What stack/project rules apply? | Project + Technology Profiles |
| What actually passed? | Evidence Bundle/History |
| Is AOS internally consistent? | Governance + mutation verification |

This boundary lets README stay rich and friendly without duplicating executable policy.

---

# Architecture decisions

Current v9 direction:

- ADR-006 — Vertical Slice → optional Technology Profile
- ADR-007 — resources/references → on-demand
- ADR-008 — deterministic Context Broker
- ADR-009 — Approval Engine + executable Evidence Bundle
- ADR-010 — verified provenance + Execution Gate + Evidence History
- ADR-011 — risk/affected-area capability routing
- ADR-012 — merge-safe durable Boot Memory
- ADR-013 — sanitized two-phase consumer installation
- ADR-014 — README as complete user-facing capability map
- ADR-015 — one-command collision-safe bootstrap
- ADR-016 — thin remote launchers for zero-setup onboarding
- ADR-017 — v9.0 Harness: 114-lesson 1:1 distillation, Context Hydration, Diff Gate, runtime hooks & zero-dep MCP
- ADR-018 — Universal Engineering Methodology: Six Pillars, model-neutral 5-role separation (Author ≠ Reviewer), priority-2 hydration non-starvation & optional UI annex

---

# Contributing

Before submitting a non-trivial AOS change:

```bash
python .agent/aos.py gate --brief
python .agent/aos.py diff-check
python .agent/aos.py doctor
python .agent/01-core/evidence_recorder.py --check governance_compile
python .agent/01-core/evidence_recorder.py --check governance_verify
```

Use a branch/PR for AOS self-development. Merge only after final CI and completed-state verification are green.

---

# License

MIT License — see [LICENSE](LICENSE).

---

<p align="center">
  <strong>AOS v9.0.0</strong><br>
  114-Lesson Constitutions · Budgeted Hydration · Diff Gate & Hooks · Zero-Dep MCP · 58 Checks & 42/42 Mutations
</p>
