# Changelog

All notable changes to **AOS (Agent Operating System)** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [9.0.0] — 2026-12-07

**AOS v9.0.0 — The Executable Governance & Harness Release.**
Evolves AOS from a portable rule & execution-gate runtime into a deterministic, zero-dependency Agent Operating System with live runtime hooks, a local stdio MCP server, a unified CLI, budget-capped context hydration, and 100% traceable engineering constitutions.

### Added
- **Unified CLI (`.agent/aos.py`)**: Single entrypoint for `start`, `gate`, `hydrate`, `diff-check`, `check`, `archive`, `sync`, `map`, `doctor`, `record-mistake`, `checkpoint`, `verify`, and `mcp`.
- **10 Stack-Agnostic Engineering Constitutions (`.agent/05-references/books/constitutions/`)**: Distilled from all 16 reference books (Lessons `L001`–`L114`) with 1:1 machine-verified traceability in `knowledge-traceability.json`:
  - `arch-constitution.md`, `ddd-constitution.md`, `security-constitution.md`, `perf-constitution.md`, `resilience-constitution.md`, `testing-qa-constitution.md`, `devops-sre-constitution.md`, `integration-constitution.md`, `refactoring-legacy-constitution.md`, `agent-reasoning-constitution.md`.
- **Context Hydrator & Budget Cap (`.agent/01-core/context_broker.py`)**: Compiles resolved capabilities into a single deduplicated, token-budgeted Mission Brief (`<= 180` lines) via `aos.py gate --brief` or `aos.py hydrate`.
- **Deterministic Diff Gate (`.agent/01-core/diff_gate.py`)**: Enforces declared `affected_areas` scope, sensitive path risk flags (`security_boundary`, `data_migration`, `production_change`), OWASP ASI06 governance-file protection, OWASP A03 dependency manifest warnings, and secret-leak scanning on actual Git changes.
- **Runtime Safety Hooks (`.agent/hooks/`)**:
  - `pre_tool_guard.py`: Blocks direct `.env`/private-key access, destructive shell commands (`rm -rf /`, `git push --force main`, `git reset --hard`, `DROP DATABASE`), and blind subagent overwrites on >500-line files.
  - `stop_gate.py`: Blocks completion/commits when Diff Gate fails or medium/sensitive tasks lack fresh passing executable evidence matching the active `task_id`.
- **Zero-Dependency Local MCP Server (`.agent/01-core/mcp_server.py`)**: Exposes 7 native JSON-RPC stdio tools (`aos_boot`, `aos_gate`, `aos_diff_gate`, `aos_verify`, `aos_search_knowledge`, `aos_record_mistake`, `aos_doctor`) for Claude Code, Cursor, Windsurf, and MCP-compatible agents.
- **Adapter Sync Engine (`.agent/01-core/adapter_sync.py`)**: Generates and drift-checks 8 managed tool adapters & hooks (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.cursor/rules/aos.mdc`, `.windsurfrules`, `.windsurf/rules/aos.md`, `.github/copilot-instructions.md`, `.claude/settings.json`).
- **AOS Doctor & Auto Codebase Mapper (`.agent/01-core/doctor.py`, `.agent/01-core/codebase_mapper.py`)**: Diagnoses Init Fossilization, adapter drift, missing traceability, unwired files, and normative model-neutrality violations (Check #6); auto-indexes repository structure.
- **Living Memory Manager (`.agent/01-core/memory_manager.py`)**: Auto-escalates recurring learned mistakes at `3/3`, auto-archives stale entries older than 30 days, and writes merge-safe checkpoints.
- **Universal Engineering Methodology & Multi-Role Delivery (`ADR-018`)**: Distilled Six Pillars, model-neutral 5-Role Matrix (`Low`/`Medium`/`High` abstract tiers), Engineering Candor, ~60% Context-Health Advisory, and Institutional Regression Loop in `.agent/01-core/collaboration-rules.md`; 7-step Independent Auditor Gate (`P0/P1/P2`, Live Status Log, single-writer worktree safety, `--ff-only`, rollback checkpoints) in `.agent/03-workflows/multi-role-delivery.md`; priority-2 `agent-reasoning` hydration non-starvation; and an optional 8-principle UI annex scoped strictly to UI projects in `.agent/03-workflows/improve-user-experience.md`.
- **6 Auto-Detected Technology Profiles (`.agent/profiles/technology/`)**: `node-typescript`, `python-backend`, `go-rust`, `dotnet-angular`, `mobile-app`, and `full-stack-web` (including Flutter/Dart `pubspec.yaml` detection).
- **Expanded Governance Harness (`GOV-T47`–`GOV-T58`)**: Total **58 governance checks**, **42/42 mutation tests**, and **16/16 Golden Routing Evals**.

### Changed
- **Zero-Shell Evidence Recorder (`.agent/01-core/evidence_recorder.py`)**: Switched command execution to `shell=False` with timeout enforcement, `git_head`, filtered `changed_files`, and bounded `stderr_tail` diagnostics while preserving SHA-256 tamper-evident history archives.
- **Lean Consumer Distribution (`.agent/install.py`)**: Excludes the raw 202 KB book archive from consumer target installs while shipping all 10 constitutions and `knowledge-traceability.json` (preserving the archive in AOS source).
- **Safe `v8 -> v9` Upgrade Compatibility**: Preserves user memory (`project-context.md`, `decisions.md`, `learned-mistakes.md`, `active-tasks.md`) and backs up previous runtime state to `.agent/backups/last-upgrade/` without triggering false version-drift failures on upgraded consumer repos.

### Security
- Added strict Git ref validation in `diff_gate.py` to prevent Git option injection.
- Added `-uall` to Git porcelain status queries so untracked files inside new directories cannot bypass scope or secret checks.
- Clamped MCP server `timeout_seconds` (`[1, 600]`) and `max_hits` (`[1, 50]`) bounds.
- Tightened `pre_tool_guard.py` destructive path boundary regexes and `stop_gate.py` `task_id` freshness verification.

### Fixed
- Fixed `_norm()` in `diff_gate.py` stripping leading dots on dotfiles (`.env`, `.github/workflows`).
- Fixed Python bytecode (`__pycache__/*.pyc`) triggering false `OUT_OF_SCOPE` blocks in non-Python consumer repos.
- Fixed same-second `.pyc` cache collisions in `test_v9_harness.py` during mutation verification.
- Fixed `GOV-T13` profile-gate test failing on full-stack consumer repos (`.NET + Angular`, `Node + Python/Go/Rust`) where `full-stack-web` is auto-activated.

---

## [8.0.0-rc.1] — Previous Release Candidate

- Introduced zero-setup remote launchers (`bootstrap.sh`, `bootstrap.ps1`), safe conflict-checked installer (`install.py`), project discovery (`bootstrap.py`), Task Contract + Execution Gate (`execution_gate.py`), SHA-256 Evidence Recorder, 46 governance checks, and 33 mutation tests.
