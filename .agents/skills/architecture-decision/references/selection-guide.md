# Python architecture selection guide

Load this reference when comparing architecture styles, evaluating whether a codebase is
Hexagonal, or proposing a package layout. Treat the trees as examples, not scaffolds.

## Choose by current forces

| Situation | Start with | Add complexity only when |
|---|---|---|
| Library, CLI, job, or small CRUD service | Cohesive modules in one `src/` package | Distinct business capabilities or external boundaries evolve independently |
| Business application with several capabilities | Feature-first modular monolith | A feature needs isolated domain rules, adapters, ownership, or deployment |
| Stable domain with important database, broker, vendor, filesystem, or transport boundaries | Ports and adapters inside the affected feature | The core must remain independent of those technologies or needs controlled test doubles |
| Monorepo with multiple applications and reused components | `uv` workspace or Polylith-style components | Reuse and independent applications are real, not anticipated |
| Multiple services | Separate deployables | Scaling, isolation, compliance, availability, or team ownership is independently required |

DDD tactical patterns are optional. Use entities, value objects, aggregates, and domain
events only where domain language and invariants need them; do not mirror every database
table with an aggregate and repository.

## Recognize Hexagonal Architecture

Evidence that supports the label:

- Business and application code runs without importing the web framework, ORM, database
  driver, broker, or vendor SDK.
- Inbound adapters translate HTTP, CLI, messages, or jobs into application use cases.
- Outbound ports describe capabilities needed by the application; concrete adapters
  implement them.
- Dependencies point from adapters toward the core. A composition root performs the
  concrete wiring.
- Domain tests need no I/O, use-case tests can control boundary behavior, and adapters
  have integration or contract tests.

Evidence that is insufficient on its own:

- Source code lives under `src/`.
- Files are named `models.py`, `services.py`, or `repositories.py`.
- Every class has an interface or is provided through dependency injection.
- An ORM model and a similarly shaped data class both exist.

## Prefer feature-first packages

For an ordinary modular application, keep behavior that changes together close:

```text
src/package_name/
├── orders/
│   ├── domain.py
│   ├── application.py
│   ├── ports.py              # only when orders owns real boundaries
│   └── adapters/
│       ├── http.py
│       └── sqlalchemy.py
├── billing/
│   └── ...
└── bootstrap.py              # composition root
```

Do not force every feature to contain every file. A small feature may be one module. A
large feature may split use cases, domain types, or adapters into packages when the files
have distinct reasons to change.

A global layer-oriented layout can be reasonable for one narrow bounded context:

```text
src/package_name/
├── domain/
├── application/
├── adapters/
│   ├── inbound/
│   └── outbound/
└── bootstrap.py
```

Avoid this layout when it scatters each feature across global folders and makes unrelated
features change together.

Expose deliberate application entry points or public contracts from each feature. Other
features must not import its adapters, persistence models, or private modules. Resolve a
cycle by clarifying ownership or by placing a narrow port on the consuming side; do not
introduce an event bus merely to avoid a direct in-process call.

## Model data deliberately

- A domain model represents business meaning and invariants.
- An ORM model represents persistence mapping, identity, relationships, and storage
  constraints.
- An API DTO represents a transport contract, validation, and serialization.

Use one representation when these concerns genuinely coincide and framework coupling is
acceptable. Use separate representations when their invariants, ownership, lifecycle, or
compatibility requirements differ. Boundary mapping is useful duplication; three
near-identical models created by habit are not.

## Design repositories around behavior

Create a repository port when application behavior must persist or reconstitute a domain
concept without depending on storage details. Prefer operations in the language of the
use case or aggregate over a universal `GenericRepository[T]` CRUD base.

Direct ORM access can be the simpler design for a small data-centric operation with no
independent domain policy. Do not hide every query behind an interface solely to claim
Hexagonal Architecture.

## Check the recommendation

Before accepting a design, answer:

1. Which concrete problem does each new boundary solve now?
2. Can dependencies be drawn with arrows pointing toward the business behavior?
3. Which technology can change without changing the core?
4. Which important test becomes simpler or more reliable?
5. What code or ceremony can be removed?
6. Can the migration be delivered incrementally without a big-bang rewrite?

## Sources and influence

This guide is an original, narrower adaptation informed by the MIT-licensed
[`wshobson/agents` architecture-patterns skill](https://github.com/wshobson/agents/tree/main/plugins/backend-development/skills/architecture-patterns).
It intentionally replaces that skill's pattern-first posture with progressive complexity
and feature-first packaging for this repository.
