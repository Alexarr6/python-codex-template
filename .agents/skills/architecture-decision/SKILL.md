---
name: architecture-decision
description: Select and document the smallest suitable Python application architecture. Use when creating or materially reorganizing package boundaries, separating domain models from ORM or API models, introducing repository ports and adapters, resolving dependency cycles, or deciding among cohesive modules, a modular monolith, Hexagonal Architecture, a Polylith/workspace, and services. Do not use for localized changes or to impose DDD or Hexagonal Architecture without real boundaries.
---

# Architecture Decision

Produce a concrete recommendation, dependency rules, a minimal package sketch, testing
boundaries, migration steps, and rejected alternatives. Do not implement a material
architecture change until the developer has accepted it, unless the request already
specifies the choice.

1. Inspect the current execution flow, imports, data ownership, tests, deployables, and
   external integrations. Separate observed constraints from assumptions.
2. Identify the forces that matter: domain complexity, rate of change, number of
   integrations, independent deployment or ownership, reuse, transactional boundaries,
   and the tests that must run without I/O.
3. Start with cohesive modules or a feature-first modular monolith. Read
   [the selection guide](references/selection-guide.md) when comparing patterns,
   deciding whether the current code is actually Hexagonal, or sketching packages.
4. Introduce a port only for a real boundary the application must control. Define it on
   the consuming side, express use-case needs rather than generic CRUD, and keep its
   adapter replaceable without changing the core.
5. Keep framework, ORM, transport, and vendor types at the edge when their coupling
   would leak into business rules. Split domain, persistence, and API models only when
   they have different invariants, lifecycles, ownership, or change pressure.
6. Put dependency wiring in one composition root. Keep domain and application code free
   of imports from concrete adapters; do not create empty architectural folders.
7. Test pure domain behavior directly, use cases through controlled ports, adapter
   contracts against real dependencies where practical, and end-to-end critical flows.
8. After the developer accepts a durable material decision, record it and its rejected
   alternatives in the active task when one exists, and create or link an ADR when the
   repository policy requires one. Include a reversible migration path for an existing
   codebase.

A `src/` layout, a `models/` directory, repository classes, dependency injection, or
interfaces do not by themselves make a system Hexagonal. The defining evidence is the
direction of dependencies and the isolation of real inbound and outbound boundaries.
