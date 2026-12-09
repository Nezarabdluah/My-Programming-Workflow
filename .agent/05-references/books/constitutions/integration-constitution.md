# Integration, Network & API Craft Constitution (AOS v9.0)

> Stack-agnostic network, wire-security, and API design directives distilled from Wireshark Network Analysis, Enterprise Integration Patterns, and REST/Event Architecture.
> Covers Lessons: L10, L14, L19, L83, L84, L85, L86.

## 1. Wire Mechanics & Network Forensics (L10, L83, L84, L85)
1. **Evidence Before Optimization (L83, L85)**: Diagnose slow endpoints using timing waterfalls, traces, or packet captures — never blame the network or code on hunches. Allocate explicit per-hop latency budgets inside end-to-end SLOs.
2. **Ban Chatty N+1 Network Calls (L10, L85)**: Collapse sequential client-server round-trips into batched queries, bulk endpoints, or server-side aggregation. Reuse persistent connections/HTTP multiplexing (`keep-alive`, HTTP/2) via shared clients — never instantiate a fresh HTTP client per request.
3. **Wire Trust & Transport Hygiene (L84)**: Enforce TLS with verified certificate chains and monitored expiry across external and internal service hops. Plaintext sensitive traffic anywhere is a blocker; validate DNS/webhook endpoints against SSRF and spoofing.

## 2. Network-Aware API Contracts (L14, L86)
4. **Semantic HTTP & Explicit Versioning (L83, L86)**: Use HTTP verbs and status codes strictly per RFC semantics (idempotent `PUT`/`DELETE`, proper `201`/`204`/`400`/`401`/`403`/`404`/`409`/`422`/`429`). Version breaking external contracts explicitly with documented deprecation/sunset timelines.
5. **Mandatory Idempotency for Side Effects (L86)**: Every financial, billing, order-creation, or non-idempotent write endpoint MUST require an Idempotency-Key with server-side deduplication so retries never double-charge or duplicate records.
6. **Cache Headers & Payload Hygiene (L86)**: Emit explicit `Cache-Control` / `ETag` headers for cacheable reads (`no-store` for sensitive data), enforce bounded pagination and payload size limits, and compress large responses.

## 3. Event-Driven Decoupling & System Boundaries (L14, L19)
7. **Publish-Subscribe Decoupling (L19)**: Decouple cross-domain reactions via asynchronous events/queues rather than synchronous request chains. Consumers must tolerate out-of-order delivery, duplicates (idempotent handlers), and dead-letter queues (DLQ) for poison messages.
8. **System-of-Systems Boundary Contracts (L14)**: External integrations live behind typed Gateways/ACLs with schema validation, explicit rate-limit handling (`Retry-After`), and graceful degradation when upstream systems fail.
