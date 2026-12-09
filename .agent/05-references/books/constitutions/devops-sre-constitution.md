# DevOps, SRE & Delivery Stewardship Constitution (AOS v9.0)

> Stack-agnostic delivery, observability, SRE, IaC, and engineering process directives distilled from Google SRE, Sommerville Software Engineering, and AOS Enterprise DevOps Skill.
> Covers Lessons: L12, L78, L80, L81, L82, L103, L104, L105, L106, L107 + OPS Anchors `[OPS-SIGNALS]`, `[OPS-SLO]`, `[OPS-PRR]`, `[OPS-ROLLBACK]`, `[OPS-DORA]`.

## 1. Requirements Traceability & Delivery Hygiene (L12, L78, L80, L81, L82)
1. **INVEST & Traceable Acceptance (L12, L78)**: Every non-trivial task carries testable Given/When/Then acceptance criteria before coding and maintains a clear Requirement -> Design -> Test trace. Unmeasurable requirements go back for clarification.
2. **Proportional Process & Release Hygiene (L80, L81, L82)**: Match ceremony weight to failure cost. Version every deployable artifact; give every feature flag an owner and expiry date; track technical debt with repayment plans; communicate estimates as ranges with explicit risks.

## 2. CI/CD Pipelines & Rollback Safety (L103, `[OPS-ROLLBACK]`, `[OPS-DORA]`)
3. **Deterministic Gate Chain (L103)**: Merges pass build -> tests -> static/security scans in strict order. Build artifacts once and promote immutably across stages — never rebuild per environment.
4. **Progressive Rollout & Rehearsed Rollback**: Stage production releases through canary/blue-green/progressive exposure with automated rollback triggers and backward-compatible DB migrations (expand-and-contract). Track DORA metrics (lead time, deploy frequency, change failure rate, MTTR).

## 3. Observability Trio, SLOs & Containers (L104–L107, `[OPS-SIGNALS]`, `[OPS-PRR]`)
5. **Observability Trio & Four Golden Signals (L104)**: Services emit structured logs, metrics (Latency, Traffic, Errors, Saturation), and distributed traces linked by correlation/trace IDs. Bound label cardinality to prevent metric explosions.
6. **SLOs, Error Budgets & Blameless Postmortems (L105)**: Define quantitative SLOs with time windows; alert on error-budget burn rate rather than noisy raw error counts. Postmortems focus on systemic causes and verifiable action items, never blame.
7. **IaC, Secrets & Container Probes (L106, L107)**: No manual console drift in shared environments — codify infrastructure and keep staging/production parity. Store secrets in vaults with rotation (never in repos). Every container declares distinct liveness and readiness probes, CPU/memory bounds, and graceful shutdown.
