# Testing & QA Detective Constitution (AOS v9.0)

> Stack-agnostic testing, TDD, static analysis, and detective-mode QA directives distilled from Google Testing, Beck TDD, Sommerville, GoF Fixtures, and AOS QA Master v3.2.
> Covers Lessons: L21, L22, L51, L79 + QA Anchors `[QA-DETECTIVE]`, `[QA-L0-LOGIC]`, `[QA-PYRAMID]`.

## 1. Test Pyramid, TDD & Boundary Discipline (L21, L22, L51)
1. **Pyramid Economics (L21)**: Fast, isolated unit tests must outnumber slow E2E tests by an order of magnitude. Keep E2E focused on critical user journeys and smoke paths; cover edge cases and permutations at unit/API layers.
2. **Assert Behavior, Not Internals (L21)**: Test observable outputs, state transitions, and contracts — never private methods or incidental implementation details. Mock external boundaries (HTTP, clock, DB, queues) only; never mock the domain logic under test.
3. **Red-Green-Refactor Discipline (L22)**: For bug fixes and core business rules, reproduce or specify the requirement with a failing test first, write the minimal code to turn green, then refactor while green.
4. **Clean Test Fixtures & Object Mothers (L51)**: Construct valid domain test data through shared Builders/Object Mothers rather than sprawling inline setup. Keep arrange blocks concise; explicitly choose cloning vs rebuilding for heavy fixtures.

## 2. QA Detective Mode & Layer-0 Business Logic (`[QA-DETECTIVE]`, `[QA-L0-LOGIC]`)
5. **Investigate Before Asserting**: Before writing tests on an existing module, inspect validators, permissions, roles, database constraints, and state machines directly in the code so tests verify real invariants instead of assumptions.
6. **Layer-0 Business Logic Coverage**: Explicitly test boundary values, illegal state transitions, idempotency, permission denials (401/403/IDOR), and concurrency/double-submit edge cases before declaring a feature verified.

## 3. Reviews, Static Analysis & Escaped-Defect Feedback (L79)
7. **Static Analyzer Gates (L79)**: Type checkers, linters, and security analyzers must fail builds on violations — never sit as ignored warnings.
8. **Escaped-Defect Hardening (L79)**: Every bug that escapes into review or production becomes both a regression test and a concise checklist/memory rule so it cannot recur.
