# Performance & Database Internals Constitution (AOS v9.0)

> Stack-agnostic performance and database engineering directives distilled from SQL Execution Plans, Query Performance Tuning, and GoF Memory Patterns.
> Covers Lessons: L5, L20, L26, L29, L59, L69, L70, L72, L73, L74, L75.

## 1. Indexing & Execution Plan Discipline (L5, L20, L69, L70)
1. **SARGable Predicates & Index Seeks (L5, L69)**: Write filter predicates so the query planner uses Index Seeks instead of full scans — never wrap indexed columns in functions (`YEAR(col)`, `LOWER(col)`), avoid leading wildcards (`%term`), and match column data types to prevent implicit conversions.
2. **Leading Key Order & Covering Indexes (L69)**: Order composite index keys with equality filters first and range/sort columns last. Include projected columns in covering indexes when per-row key lookups exceed hot-path thresholds.
3. **Statistics, Cardinality & Parameter Sniffing (L70)**: Monitor statistics freshness on high-churn tables. When query latency swings wildly across inputs, diagnose parameter sniffing/skew from execution plans before rewriting SQL.
4. **Plan Cache & Ad-Hoc Storm Hygiene (L75)**: Parameterize every query — literal-embedded SQL floods plan caches and creates injection risk. Inspect query-plan regressions before applying query rewrites.

## 2. Set-Based SQL, Joins & Data Lifecycle (L29, L72, L73, L74)
5. **Set Thinking & N+1 Elimination (L72)**: Prefer set-based queries, CTEs, and window functions over row-by-row loops or N+1 queries inside loops. Always enforce server-side pagination (keyset/cursor preferred for deep pages) and select only needed columns.
6. **Workload-Engine Fit & Analytics Isolation (L74)**: Match storage/index structures to workload shape (OLTP vs analytical/columnar). Never run unguarded heavy reporting queries directly against primary OLTP transactional databases.
7. **Data Lifecycle & Partitioning (L73)**: Declare hot/warm/cold retention policies for high-growth tables at design time. Queries against partitioned tables MUST include the partition key; archival and deletion jobs must be automated, audited, and reversible.

## 3. Memory, Caching & Object Pooling (L26, L59)
8. **Cache Churn Prevention & Bounded TTLs (L26)**: Cache only high-read, bounded payloads with explicit TTLs, max-size eviction, and invalidation rules. Prevent cache stampedes (single-flight/coalescing) and never cache unbounded user-scoped lists.
9. **Flyweight & Resource Disposal (L59)**: Share immutable repeated payloads (Flyweight) separating intrinsic from extrinsic state. Pool expensive connections/buffers through framework primitives only, and dispose streams/connections deterministically (`using`/`with`/`try-finally`).
