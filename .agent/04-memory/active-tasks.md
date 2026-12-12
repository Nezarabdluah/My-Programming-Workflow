# Active Tasks — AOS v9.0.0

## T036 — AOS v9.0 Harness, 114-Lesson Distillation & Runtime Guardrails 🔴
- **State:** Done
- **Approval:** explicit Navigator approval of the v9.0.0 implementation plan.

### State History
Draft → Clarify → Approved → Planning → Ready → Executing → Validating → Done

### Acceptance Criteria
- All 114 distilled book lessons trace 1:1 into 10 wired Stack-Agnostic Constitutions with zero loss.
- Context Broker supports budgeted anchor hydration (`--hydrate`, `--brief`) with deduplication.
- Layer 2 enforcement includes `diff_gate.py` (scope, OWASP ASI06, secrets) and pre-tool/stop hooks.
- Unified CLI (`aos.py`), zero-dep MCP server (`mcp_server.py`), Doctor, Codebase Mapper, and Living Memory Manager are operational.
- All 8 AI adapters stay synced via `adapter_sync.py` with zero drift; 58 governance checks + 42/42 mutations pass.
- Boot stays ≤150 lines; default consumer installs exclude the 202KB raw book archive.

### Plan
- [x] Distill Lessons 1–114 into 10 constitutions + `knowledge-traceability.json`.
- [x] Build Context Hydrator, Diff Gate, runtime hooks, adapter sync, CLI, MCP, Doctor, and 5 Tech Profiles.
- [x] Add `GOV-T47`..`GOV-T58` (16 Golden Routing Evals, `ADR-018` methodology non-starvation & model neutrality) + 9 mutations.
- [x] Bump version to `9.0.0`, update docs/CI, and pass full verification.

### Evidence
Local full verification green: 58 governance checks, 42/42 mutations detected, Doctor HEALTHY, bootstrap smoke PASS.

### Next
Expand Golden Routing Evals as new Technology Profiles and domain capabilities are added.
