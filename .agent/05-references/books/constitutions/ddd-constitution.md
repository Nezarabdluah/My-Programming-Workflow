# DDD Constitution — Domain-Driven Design (AOS v9.0)

> Stack-agnostic directives distilled from Eric Evans' Domain-Driven Design & Enterprise Integration Patterns.
> Covers Lessons: L2, L3, L9, L25, L41, L42, L43, L44, L45, L46, L47, L48.

## 1. Strategic Design & Subdomains (L2, L25, L47)
1. **Ubiquitous Language**: Classes, functions, events, and API fields mirror exact domain terminology — never invent technical synonyms that diverge from business language.
2. **Subdomain Investment Match (L47)**: Classify every module as Core (high modeling investment: aggregates/events), Supporting (clean CRUD/services), or Generic (buy/reuse, never over-engineer).
3. **Bounded Context Autonomy (L25)**: Cross-module database table sharing is forbidden. Contexts communicate exclusively via explicit APIs or domain events, and translate foreign models through an Anti-Corruption Layer (ACL) before they touch the Domain.

## 2. Tactical Building Blocks (L3, L41–L46)
4. **Entities & Lifecycle Gates (L41)**: Entities declare identity explicitly and compare by identity only. Invalid states must be unrepresentable at construction; expose intention-revealing domain methods instead of public setters.
5. **Immutable Value Objects (L42)**: Concepts defined by attributes (Money, Email, DateRange, Address) must be immutable, self-validating at construction, and return new instances on transformation.
6. **Aggregates as Consistency Boundaries (L43)**: External callers mutate child entities strictly through the Aggregate Root. Cross-aggregate references use IDs only (never direct object navigation). One transaction modifies one Aggregate; coordinate across Aggregates via eventual consistency.
7. **Repositories & Specifications (L44)**: Repositories expose collection-like domain contracts with explicit pagination. Reusable query predicates live in Specification objects; never leak raw query builders (`IQueryable`, ORM sessions) outside Infrastructure.
8. **Factories & Pure Domain Services (L45, L46)**: Complex aggregate creation and ORM reconstitution use Factories/private constructors rather than open setters. Multi-entity business logic that belongs to no single Entity lives in pure, I/O-free Domain Services — never in application/controller blobs.

## 3. State Machines & Domain Events (L9, L48)
9. **Explicit State Transitions (L9)**: Non-trivial entity lifecycles (orders, payments, workflows) use explicit Finite State Machines or State objects with enforced allowed transitions — never ad-hoc boolean flags (`isPaid`, `isCancelled`, `isApproved`).
10. **Past-Tense Domain Events (L48)**: Significant state changes emit immutable past-tense facts (`OrderConfirmed`, `InvoiceSettled`). Every event handler must be idempotent, isolated, and retry-safe.
