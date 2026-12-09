# Implementation plan

Use Phase 0 design verification and user acceptance as the entry gate for Phase 1.
The next subphase always requires acceptance of its predecessor and any additional
scope authorization. Later scope preserves previously verified regressions.

```mermaid
flowchart LR
  P0[0 Design] --> P1[1 Core]
  P1 --> P2[2 PostgreSQL and durable primitives]
  P2 --> P3[3 Local identity]
  P3 --> P4[4 Authorization and tenancy]
  P4 --> P5[5 MFA, OIDC and machine identity]
  P5 --> P6[6 Cache and traffic controls]
  P6 --> P7[7 Audit and telemetry]
  P7 --> P8[8 Platform services]
  P8 --> P9[9 Deployment and recovery]
  P9 --> P10[10 Generator and release evidence]
```

The following table scopes work packages. IDs map to the stable requirement identifiers in REQUIREMENTS_TRACEABILITY.md. The phase verification
manifest supplies exact pytest node IDs, commands and expected services before a
subphase starts. File paths shown are ownership boundaries for the later work.

| Subphase | Requirements and expected files | Exit tests and services | Boundary |
|---|---|---|---|
| 0A | PLAN-01/02. Design, threat model, entities, decision record, traceability and acceptance docs | Documentation and traceability gate | Planning only |
| 0B | PLAN-03. Toolchain, pin inventory, lock, evidence validator | Locked install, package integrity, tooling/contract checks, advisory scan | No application or deployed services |
| 1A | CORE-01–04, DEV-01. Factory, settings, registry, lifespan, health under app/ and tests/api | Startup profile and health contracts, missing/unavailable provider rejection, dependency direction | No identity or database connectivity |
| 1B | CORE-05–09, LOG-01, OPS-01. Pure ASGI, errors, redaction, strict schemas, initial image, tests/security | Raw ASGI streaming, disconnect and concurrent context; nested DTOs, PATCH, CORS/host/forwarding, headers and log leakage; Linux container smoke | No stateful public endpoints |
| 2A | DB-01–05, TEN-01–02. infrastructure/database, migrations, tests/migrations | Real PostgreSQL roles and Alembic graph, fresh/upgrade/drift, RLS with pool reuse and direct SQL denied access | No generic cross-tenant role |
| 2B | DB-06–08, AUD-01, JOB-01, HTTP-01, DEV-02. migrations, audit contracts, outbox and idempotency repositories | PostgreSQL state/rollback, role enforcement, unique-key and idempotency races, claim recovery, bootstrap repeatability | No general dispatcher or privileged API |
| 3A | ID-01–05, LIM-01, SEC-01/04. Local account, passwords, session issuance and refresh | Postgres and Redis; login outcomes, rotation concurrency/replay, logout and revocation, signing-key rotation, limiter outage and audit failure | No production admin login |
| 3B | ID-06–08, MSG-01, JOB-02. Recovery, verification, email passwordless and durable delivery | PostgreSQL, Redis and Mailpit; neutral responses, challenge binding/expiry/reuse, mail material protected, delivery failure and session revocation | No SSO equivalence or administrator bypass |
| 4A | AUTHZ-01/02, TEN-03. Role catalog/assignments, membership and policies | PostgreSQL and Redis; wrong-tenant requests, role cycles/delegation, authoritative revocation, tenant changes and policy boundaries | No impersonation |
| 4B | AUTHZ-03, TEN-04. Field and resource filtering, quotas and admin surface with enrollment gated | PostgreSQL tests for CRUD denial, resource and field abuse, admin route unavailability until phase 5 | No live administrative access ahead of MFA |
| 5A | ID-10/11, SEC-02. MFA, recovery and step-up, Vault managed keys | PostgreSQL, Redis, Vault; TOTP replay, concurrent recovery, key rotation/failures, mandatory admin policy | No passkeys or SMS |
| 5B | ID-09/12/13, INT-03. Generic OIDC and Keycloak, early outbound policy, linking and machine identity | Keycloak, PostgreSQL and Redis; state/nonce, replay, mapping, provider outage, linking and scopes | No vendor certification |
| 6A | CACHE-01/02. Redis providers, isolation and invalidation | Real Redis multi-process, cross-tenant namespaces, stale entries, outage and stampede | No authorization from cached claims |
| 6B | LIM-02. Distributed policies and outage behavior | Real Redis concurrency, burst/TTL, configuration, Retry-After and fail-closed cases | Preserve phase 3 sensitive quota |
| 7A | AUD-02/03. Integrity chain, checkpoints, controlled queries/exports | PostgreSQL/Vault concurrent appends, modification/deletion/reorder detection and role grants | No immutability claim for unanchored evidence |
| 7B | LOG-02, OBS-01/02. OpenTelemetry, Prometheus, Grafana and Loki | Real collector and backends, cardinality/privacy checks and alert pipeline | Optional signal exporter outage independent of audit |
| 8A | JOB-03/04, MSG-02. Worker, Beat, notification lifecycle and helpers | PostgreSQL, Redis, worker processes and Mailpit; warm shutdown, dedup, crash/lease, bounded retries | At-least-once effects |
| 8B | FILE-01–03, INT-01/02. Local and S3 references, scanner, webhooks and outbound policy | MinIO and ClamAV, DNS and egress fixtures, storage/scan outages, replay and interrupted transfer | No third-party vendor claim |
| 9A | OPS-02–05, SEC-03. Compose, Nginx, CI, scans, SBOM, privacy docs | Linux Compose deployment profiles, fresh migration, drain, non-root deployment and supply-chain gates | No external deployment without approval |
| 9B | OPS-06/07. Backup/restore and incident runbooks | Restore real PostgreSQL and object data in isolation; key recovery, queue backlog and outage exercises | Deployment owner sets RPO/RTO |
| 10A | DEV-03–05. CLI generator, example, docs and performance suite | Fresh generation, lock, migrations, bootstrap, startup, scoped sample, concurrency and recorded load | Only eligible provider choices |
| 10B | OPS-08. Reference release report | All mandatory fresh evidence anchored to release commit; independent review and deployment assessment tracked separately | User acceptance and production approval remain separate |

## Entry gates

Each work package requires approval, its preceding accepted work package, all
capability dependencies listed in the registry, and availability of its listed test
services before verification. Register its exact required tests in the phase manifest
before implementation. Phase 0 is accepted. Phase 1A is the current authorized
work package. Phase 1B requires separate authorization after review of the 1A gate.

## Dependency gates

Phase 2 delivers durable security records and scoped primitives before identity.
Phase 3 introduces production-grade security throttling and audited, encrypted security
delivery before exposing dependent endpoints. Phase 3 and 4 identity routes are
restricted to development or test profiles until the Phase 5A managed-key and MFA
gates pass and production-profile verification is authorized. Phase 5B must enforce
OIDC outbound policy before enabling discovery, JWKS fetches or token exchange.
Phase 8B generalizes that policy for webhooks. Phase 6 generalizes the phase 3 limiter and
phase 7 expands the already-required durable audit. FILE-02 first requires live MinIO in
Phase 8B. The storage gate requires a reviewed pinned source build, scanner and an
isolated outbound policy test environment. See the resolution plan in
TECHNOLOGY_STACK.md. Phase 9
release validation requires approved image scans and tested secret/backup restoration.
For all work packages, T2 selection requires separate authorization and real service
verification before production enablement. T3 behavior remains unsupported unless
promoted with its own compatibility and risk decision.

## Test and acceptance policy

Use pytest unit, API, regression, security, integration, migration, concurrency and
performance suites as appropriate. Tests name behavior explicitly. Require real
services for transactional, configuration, process delivery and provider gates.
A required suite with failed, errored, skipped, xfailed, deselected, missing or zero tests
fails. Use locked development tools and archive JUnit, coverage and redacted reports
per run. Validate artifact and worktree identity. Once application tests exist, target
80% overall and 90% on security-critical modules plus all mandatory scenarios. Coverage
cannot replace security behavior. Retain proof of service versions, credentials'
role names (values excluded), migration heads and applied revisions. Validate changes
under normal application roles, separately from migration and bootstrap.

The final reference release requires all T1 entries verified, regression suites green,
fresh evidence, explicit unsupported inventory, and no unresolved high or critical
mandatory control risk. Production approval additionally requires customer-specific
settings and operating model, independent security review, restore evidence and risk
ownership.
