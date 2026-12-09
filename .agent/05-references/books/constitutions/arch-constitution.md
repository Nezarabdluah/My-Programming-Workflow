# Architecture Constitution (AOS v9.0)

> Stack-agnostic directives distilled from Clean Architecture, GoF Design Patterns, OOAD, and P of EAA.
> Covers Lessons: L1, L7, L11, L14, L15, L23, L24, L27, L31, L33, L34, L35, L36, L37, L38, L39, L40, L49, L50, L52, L53, L54, L55, L56, L57, L58, L60.

## 1. Boundaries, Dependency Direction & Ports (L1, L23, L24, L35, L36, L38, L39, L40)
1. **Inward Dependency Rule**: Core domain and business policy never import outer frameworks, ORMs, web routers, or UI libraries. Interfaces live with their consumer layer, not the implementation.
2. **Ports & Adapters (Hexagonal)**: Define an interface (Port) before implementing any external capability (DB, queue, payment, HTTP gateway). Swapping infrastructure must touch zero domain lines; core logic must run under in-memory fakes.
3. **Persistence & Delivery Deferral**: Tables never dictate domain object shape; keep ORM mappings in infrastructure. Never leak persistence entities across process or API boundaries — always use explicit boundary DTOs/view-models.
4. **Screaming Architecture & Thin Edges**: Name modules after business capabilities, not technical layers or frameworks. Controllers/handlers translate I/O only; they contain zero business rules.
5. **Visual Modeling First (L11)**: For multi-component features, sketch components and dependency arrows before coding; every box must map to a concrete module with no orphan abstractions.

## 2. Component Cohesion & Stability (L7, L27, L31, L34, L37)
6. **Depend Toward Stability (SDP/SAP)**: Stable, widely depended-on modules must be abstract and policy-focused. Volatile modules depend on stable ones — never the reverse. Break dependency cycles immediately via inversion or events.
7. **Cohesion Triad (REP/CCP/CRP)**: Group code that changes together for the same actor (CCP); version shared units cleanly instead of copy-pasting (REP); never force consumers to depend on unused types (CRP/ISP).
8. **Open-Closed Extension (L37)**: Add new behavior via new modules/strategies/events rather than editing stable cores. Ban growing type/mode switch-chains beyond 3 branches.

## 3. Creational, Structural & Behavioral Patterns (L49–L60)
9. **Controlled Creation (L49, L50)**: Manage lifetimes through DI containers rather than hand-rolled global singletons. Use Factories/Builders so invalid intermediate states are unrepresentable.
10. **Clean Translation & Layering (L52–L54)**: Isolate every third-party SDK behind one Adapter; split two-axis variation with Bridge; layer cross-cutting concerns via Decorator/Proxy without modifying business logic; expose cohesive use-case Facades.
11. **Composable Behavior (L55–L58, L60)**: Replace 3+ mode branches with Strategy; keep invariant sequences in Template Method; route cross-cutting request behaviors via Mediator/Chain of Responsibility with explicit documented order; model reusable business predicates as composable Specification objects (And/Or/Not).
12. **Streaming & Depth Guard (L53, L57)**: Stream large traversals lazily via iterators instead of eagerly materializing collections; trigger a design review when decorator/composite nesting exceeds 3 levels.
