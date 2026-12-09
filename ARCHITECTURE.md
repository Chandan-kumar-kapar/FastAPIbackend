# Architecture

The framework is a modular monolith with distinct HTTP, migration, outbox, Celery worker
and Beat processes. A module owns its application contracts, tables and events. Reference
modules share a PostgreSQL cluster and a migration graph. Module extraction requires
moving transaction ownership and replacing in-process contracts explicitly.

```mermaid
flowchart LR
  Client --> Nginx --> API --> Routes --> Services --> Domain
  Services --> Ports
  PGAdapter --> Ports
  RedisAdapter --> Ports
  ProviderAdapters --> Ports
  PGAdapter --> PG[(PostgreSQL primary)]
  RedisAdapter --> Redis[(Redis)]
  PG --> Dispatcher --> Redis --> Worker
  Worker --> PG
  Beat --> Redis
  ProviderAdapters --> Egress
  Worker --> Egress
  API --> Collector
  Worker --> Collector
```

| Layer | Owns | Depends on |
|---|---|---|
| API | Versioned routes, request/response DTOs, auth dependencies, errors | Published use cases and domain types |
| Application | Commands, queries, authorization and transactions | Domain and typed infrastructure ports |
| Domain | Policies, invariants, values and events | Standard library and dependency-free common types |
| Infrastructure | SQLAlchemy, Redis, HTTP and managed providers | Published ports |
| Composition | Application factory, settings, lifespan, worker child initialization | Concrete modules assembled at startup |
| Worker | Durable job execution and delivery policy | Shared domain rules and synchronous infrastructure |

A use case owns the unit of work. Repositories query and flush inside it. The service
decides when to commit and which audit/outbox records commit with the mutation. Each
concurrent unit of work owns its own session. Build explicit DTOs while data is loaded,
and finish transactions before remote calls and unbounded streams. Use asyncpg and
async HTTPX for API I/O, and separate psycopg engines for migrations and Celery prefork
children. Bound password hashing, blocking storage calls and filesystem work with
explicit capacity and backpressure. Enforce dependencies with an automated import check.

```mermaid
sequenceDiagram
  participant E as Trusted edge
  participant M as ASGI shell
  participant A as API dependency
  participant P as PostgreSQL primary
  participant S as Application service
  E->>M: Bounded request and sanitized forwarding metadata
  M->>A: Correlated request and validated host/origin
  A->>P: Current credential, account and membership
  A->>S: Verified principal and authorized tenant candidate
  S->>P: Begin, bind tenant, authorize resource and run operation
  S->>P: Mutation plus mandatory audit, outbox and replay record
  S-->>M: Explicit DTO or authorized stream
  M-->>E: Status, safe headers and streamed body
```

Pure ASGI middleware wraps response start and observes completion and cancellation
without buffering. Request ID and trusted proxy resolution precede logging. Browser
policy and safe response headers apply to ordinary and error responses. Late streaming
failures close the stream and emit sanitized outcome. Liveness is process-only.
Readiness uses bounded mandatory checks and returns 503 during drain. The deployment
initiates draining before server termination.

Use strict nested DTOs, explicit writable/readable fields and stable pagination.
Map errors to RFC 9457 Problem Details with stable codes and request IDs. Preserve
authentication challenges, Retry-After, 204/304 and protocol/stream semantics.
Require conditional updates where declared and return 412 for failed preconditions.

## Decision record

| ADR | Decision | Consequence |
|---|---|---|
| ADR-001 | Modular monolith with layered ports and process-local composition | One transaction boundary and one migration graph. |
| ADR-002 | Shared PostgreSQL and transaction-local RLS in both tenant modes | Alternate engines need independent evidence for mandatory controls. |
| ADR-003 | Server-side sessions and primary checks on protected operations | Short-lived JWTs reference authoritative identity and session state. |
| ADR-004 | Redis split by reliability class, PostgreSQL outbox, Celery prefork | Isolate cache eviction from security counters and broker. Reconcile at-least-once external effects. |
| ADR-005 | Keycloak generic OIDC, Vault keys, SMTP/Mailpit, local and S3-compatible storage | Verification applies to the chosen provider and version. Mailpit is local/test. |
| ADR-006 | Linux Compose and Nginx reference | Private service networks, separate migration job and explicit drain. |
| ADR-007 | Shared capability registry for configuration and generation | Selection requires valid capabilities, dependencies and profile eligibility. |

Use immutable Pydantic settings for local, development, testing, QA, UAT, staging and
production. Local development may load dotenv. Production requires injected secret
references and validates TLS, hosts/proxies/origins, provider readiness, audit, limiter,
isolation and administrator MFA. Compose exposes Nginx alone in the production reference.
A one-shot migrator and bootstrap job use distinct identities. Identity, mail capture,
storage and telemetry run in appropriate profiles. Configure issuer, origins, retention,
limits, disruption tolerances, secret ownership, storage and recovery per deployment.

## Middleware and trust boundary decisions

For Phase 1B design review, the outer-to-inner HTTP order is trusted proxy
normalization, correlation/context and redacted timing, response security headers,
host/transport checks, anonymous edge limits, CORS, bounded exception translation,
incremental body limits, then routing and authentication. Validate trusted
socket peers before accepting forwarded values. CORS preflight ends before route
authentication and still passes host and anonymous edge limits. CORS must wrap
translated route errors. If framework server-error middleware currently owns an
exception, place the response header and CORS decorators outside that boundary.
Cookie mutation CSRF and account/tenant quotas run after authentication supplies
the relevant identity and before a handler can mutate state. ASGI implementations
reset request context in a finally block and preserve send/receive semantics. Phase
1B must prove this wrapping order against the actual error and streaming paths.
