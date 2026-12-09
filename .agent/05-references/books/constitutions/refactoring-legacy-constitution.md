# Refactoring & Legacy Rescue Constitution (AOS v9.0)

> Stack-agnostic refactoring and legacy-code safety directives distilled from Martin Fowler's Refactoring and Michael Feathers' Working Effectively with Legacy Code.
> Covers Lessons: L13, L14, L93, L94, L95, L96, L97, L98, L99, L100, L101, L102.

## 1. Refactoring Discipline & Smell Triage (L13, L93–L97)
1. **Two-Hat Rule (L13)**: Never mix behavioral feature additions with structural refactoring in the same commit/change set. Keep tests green at every small step; never attempt "big bang" rewrites.
2. **Named Code Smells (L93)**: Cite concrete smells in reviews (Long Method, Feature Envy, Primitive Obsession, Shotgun Surgery, Message Chains, Middle Man) rather than vague style opinions. Track deferred smells with explicit tickets.
3. **Method & Feature Placement (L94, L95)**: Extract cohesive units named by *what* they do (never `step1`/`helper2`). Prefer declarative query pipelines over complex accumulator loops. Move behavior onto the data it operates on (eliminate Feature Envy and `a.b.c.d` chains); delete pure pass-through shells.
4. **Flatten Conditionals (L96)**: Flatten nesting beyond 2–3 levels using early Guard Clauses. Promote recurring type/mode switches into polymorphism or Strategy objects; replace fragile null-checks with Null Objects or explicit Result/Option types.
5. **Sequenced Big Refactorings (L97)**: Split multi-axis inheritance hierarchies before they tangle; strip presentation logic out of domain/application layers via small, green, reversible commits.

## 2. Legacy Code Safety — Feathers Protocol (L14, L98–L102)
6. **Pin Before Touch — Characterization Tests (L14, L99)**: Never modify untested legacy logic before pinning its current observable behavior with Characterization Tests or narrowly scoped Golden Masters. Dispose of exploratory spike branches after learning.
7. **Seams & Breaking Hidden Dependencies (L98, L100)**: Create an enabling Seam (extract interface, parameterize constructor, wrap static/clock/filesystem calls) before editing untestable cores. Constructors must do zero I/O or hidden singleton lookups; sprout new tested modules at the edges or wrap cleanly with zero behavior change.
8. **Pinch Points & Two-Commit Discipline (L101)**: Identify narrow Pinch Points covering wide behavior and write characterization tests there first. Keep testability-enabling edits in a separate commit from behavioral or structural reshaping.
9. **Strangler Fig Migration (L102)**: Replace legacy subsystems traffic-slice by traffic-slice behind a routing facade. Prove output parity via shadowing/dual-run comparisons before cutover, and delete legacy code only after full reroute and monitoring clearance.
