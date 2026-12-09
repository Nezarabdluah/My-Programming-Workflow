# Resilience, Concurrency & Dependability Constitution (AOS v9.0)

> Stack-agnostic concurrency, fault-tolerance, scaling, and DR directives distilled from Enterprise Patterns, Systems Engineering, and Database Concurrency Science.
> Covers Lessons: L8, L11, L17, L18, L28, L30, L71, L76, L77.

## 1. Transactions, Locking & Deadlock Prevention (L8, L17, L71)
1. **Short Transactions Only (L71)**: Never hold open database transactions across network I/O, external HTTP calls, or user think-time. Declare isolation level explicitly per use-case rather than relying on accidental defaults.
2. **Global Lock Ordering & Index-Backed Writes (L71)**: When mutating multiple tables/entities in one unit of work, ALWAYS acquire/update them in one consistent global order (e.g., alphabetical/hierarchical by ID) to prevent deadlocks. Never run `UPDATE`/`DELETE` without an indexed predicate (prevents lock escalation).
3. **Optimistic Concurrency & Distributed Locks (L8, L17)**: Protect shared mutable state with optimistic concurrency tokens/row-versions and safe rollback on conflict. In multi-instance deployments, in-process mutexes/locks are prohibited for cross-node coordination — use a distributed lock or atomic DB constraint.
4. **Transient Deadlock Retry (L71)**: Treat deadlocks and transient lock timeouts as recoverable in idempotent operations: retry with bounded exponential backoff + jitter (max 3 attempts).

## 2. Fault Tolerance, Sagas & Horizontal Scaling (L18, L28, L30)
5. **Timeouts, Retries & Circuit Breakers (L30)**: Every outbound network/DB/RPC call MUST define an explicit timeout. Pair retries with idempotency keys, exponential backoff + jitter, and circuit breakers to prevent cascading failures.
6. **Command Pattern, Sagas & Outbox (L18)**: For multi-step, long-running, or undoable mutations, encapsulate actions as serializable Commands/Jobs paired with Compensating Actions (Saga) and a transactional Outbox for crash-safe replay.
7. **Stateless Horizontal Scaling (L28)**: Application instances must hold zero sticky local state (sessions, temp files, locks belong in external stores) so any instance can die and respawn without data loss.

## 3. Dependability & Disaster Recovery Reality (L76, L77)
8. **Restore-Proven Backups & RPO/RTO Contracts (L76)**: Every production dataset declares explicit RPO and RTO targets. Backups are only considered valid when verified by automated restore drills — never by a "backup succeeded" log alone.
9. **Dependability Matrix (L77)**: Critical features declare their required availability, reliability, safety, and security properties up front and back each claim with tests, monitors, or drills — never prose.
