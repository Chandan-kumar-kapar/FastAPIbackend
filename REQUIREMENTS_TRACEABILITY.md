# Requirements traceability

Generated from capabilities.json. Sections refer to the enterprise brief. Each
acceptance entry identifies required future evidence unless marked VERIFIED.
Phase 0 enables zero runtime capabilities and none is deployment eligible.

| ID | Requirement | Tier / phase | Brief | Dependencies | Implementation | Verification | Runtime | Deployment | Acceptance evidence |
|---|---|---|---|---|---|---|---|---|---|
| PLAN-01 | Architecture and decisions | T1 / 0 | 1–4,34,38 | — | IMPLEMENTED | VERIFIED | DISABLED | NOT_ELIGIBLE | Documentation and phase plan checks (run result and input hashes under verification/phase_0/) |
| PLAN-02 | Threat model and normalized schema | T1 / 0 | 7–9,23,30,38 | PLAN-01 | IMPLEMENTED | VERIFIED | DISABLED | NOT_ELIGIBLE | Entity and security design review (run result and input hashes under verification/phase_0/) |
| PLAN-03 | Reproducible inventory and evidence | T1 / 0 | 2,26,33,36,38 | PLAN-01 | IMPLEMENTED | VERIFIED | DISABLED | NOT_ELIGIBLE | Lock, import, audit and inventory checks (run result and input hashes under verification/phase_0/) |
| CORE-01 | Typed settings, profiles and provider registry | T1 / 1 | 2,22 | PLAN-03 | IMPLEMENTED | VERIFIED | DISABLED | NOT_ELIGIBLE | Unsafe profile and unsupported selection rejection (Phase 1A gate under verification/phase_1a/) |
| CORE-02 | Factory, lifespan and immutable resource state | T1 / 1 | 3,25 | CORE-01 | IMPLEMENTED | VERIFIED | DISABLED | NOT_ELIGIBLE | Per-instance resource initialization and shutdown (Phase 1A gate under verification/phase_1a/) |
| CORE-03 | Liveness, readiness and dependency deadlines | T1 / 1 | 24–25 | CORE-02 | IMPLEMENTED | VERIFIED | DISABLED | NOT_ELIGIBLE | Dependency loss and probe behavior (Phase 1A gate under verification/phase_1a/) |
| CORE-04 | Dependency direction and async execution | T1 / 1 | 3,25 | CORE-02 | IMPLEMENTED | VERIFIED | DISABLED | NOT_ELIGIBLE | Architecture checks and event loop responsiveness (Phase 1A gate under verification/phase_1a/) |
| CORE-05 | Pure ASGI, trusted proxies and request context | T1 / 1 | 12,16 | CORE-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Streaming, cancellation and context leak tests |
| CORE-06 | Host, CORS, CSRF and transport headers | T1 / 1 | 14,16 | CORE-05 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Forged forwarding and cross-origin mutations |
| CORE-07 | DTO, Problem Details, conditional and protocol responses | T1 / 1 | 14–15 | CORE-05 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Strict nested inputs, PATCH, problem/204/304 and preconditions |
| CORE-08 | Request bounds and cancellation | T1 / 1 | 14,16,25 | CORE-05 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Bounded body, overload and disconnect tests |
| CORE-09 | API versioning, OpenAPI and reusable helpers | T1 / 1 | 14,17 | CORE-07 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Versioning contract and helper boundary tests |
| LOG-01 | Structured logs, taxonomy, timing and redaction | T1 / 1 | 12,16 | CORE-05 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Token/PII leakage regression |
| DEV-01 | Locked dev tooling and verify/doctor commands | T1 / 1 | 26,31,36 | PLAN-03 | IMPLEMENTED | VERIFIED | DISABLED | NOT_ELIGIBLE | Empty/skipped suite rejected and artifact verification (Phase 1A gate under verification/phase_1a/) |
| OPS-01 | Initial reference container | T1 / 1 | 27 | CORE-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Python pin, non-root startup and smoke |
| DB-01 | PostgreSQL, SQLAlchemy, asyncpg and psycopg | T1 / 2 | 8–9 | CORE-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Real async API and sync driver transactions |
| DB-02 | Session, repository, unit of work and pooling | T1 / 2 | 3,8 | DB-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Commit, rollback, load strategy and concurrent sessions |
| DB-03 | Alembic migration lifecycle and drift | T1 / 2 | 8 | DB-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Fresh install, upgrade, head/drift and safe rollback |
| DB-04 | Distinct owner, migration, bootstrap, API and worker roles | T1 / 2 | 7–9 | DB-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Effective grants and RLS privileges under real roles |
| DB-05 | Base models and constrained queries/pagination | T1 / 2 | 8 | DB-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Stable cursors, supported operator and bound tests |
| DB-06 | Global identity uniqueness and tenant relationship constraints | T1 / 2 | 7–9 | DB-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Concurrent create/restore and composite FK tests |
| DB-07 | Primary reads for sensitive state | T1 / 2 | 5–8 | DB-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Stale replica inputs cannot authorize |
| DB-08 | Encryption metadata and blind-index invariants | T1 / 2 | 8,23 | DB-06 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Unique rotation schema and staged coexistence tests |
| TEN-01 | Shared-db tenant context and RLS | T1 / 2 | 7,9 | DB-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | No context, wrong context and pooled transaction tests |
| TEN-02 | Single-tenant profile with the same isolation | T1 / 2 | 7 | TEN-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Bootstrap and runtime scope in both modes |
| AUD-01 | Durable transactional audit and security event primitives | T1 / 2 | 9,13 | DB-04, TEN-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Audit rollback, append grants and independent denial |
| JOB-01 | Transactional outbox primitives | T1 / 2 | 9,18 | DB-02, TEN-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Concurrent claims and rollback consistency |
| HTTP-01 | Durable idempotency and replay ownership | T1 / 2 | 14 | DB-02, TEN-01, AUD-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Parallel duplicates, mismatch, crash and authorization tests |
| DEV-02 | Bootstrap, demo seeding and first-admin guards | T1 / 2 | 31 | DB-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Concurrency and protected environment rejection |
| ID-01 | User lifecycle, registration and invitations | T1 / 3 | 5.3 | DB-06, AUD-01, LIM-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Account state and authorization transitions |
| ID-02 | Local username/email password and Argon2id | T1 / 3 | 5.1,5.4–5.5 | ID-01, SEC-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Invalid credentials, work-factor and rehash tests |
| ID-03 | Session-bound JWT and server-side sessions | T1 / 3 | 5.7–5.8 | ID-02, DB-07 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Signature, claims, revocation and expiration |
| ID-04 | Opaque refresh rotation and reuse handling | T1 / 3 | 5.7 | ID-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Single atomic winner and family revocation |
| ID-05 | Session listing, logout and cleanup contract | T1 / 3 | 5.8,5.10 | ID-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Current/all-device revocation and timeout |
| ID-06 | Email verification and neutral recovery/reset | T1 / 3 | 5.9–5.11 | ID-03, MSG-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Token replay, expiry and session invalidation |
| ID-07 | Policy-controlled email magic links | T1 / 3 | 5.1,5.9 | ID-06 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Purpose/policy guards and token reuse |
| ID-08 | Policy-controlled email OTP | T1 / 3 | 5.1,5.9 | ID-06 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Attempt bound, expiry and one-time use |
| SEC-01 | Lockout and enumeration resistance | T1 / 3 | 5.5 | LIM-01, AUD-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Neutral outcomes across account states |
| SEC-04 | Key-purpose separation and local development signing | T1 / 3 | 5.7,23 | CORE-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Signing rotation and production startup guard until Vault |
| LIM-01 | Redis sensitive throttle with fail-closed operation | T1 / 3 | 5,11 | CORE-01, AUD-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Real Redis contention and outage tests |
| MSG-01 | Verification/reset delivery and SMTP/Mailpit | T1 / 3 | 5,19 | JOB-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Encrypted courier material and real SMTP capture |
| JOB-02 | Minimal durable security-message delivery | T1 / 3 | 5,18–19 | MSG-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Queue outage and recovery without plaintext |
| AUTHZ-01 | Role, permission and hierarchy enforcement | T1 / 4 | 6 | DB-07, TEN-01, ID-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Cycle, stale-grant and escalation denial |
| AUTHZ-02 | ABAC and constrained delegated access | T1 / 4 | 6 | AUTHZ-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Deny precedence and delegation boundary |
| AUTHZ-03 | Resource/action/field access and administrative APIs | T1 / 4 | 6,14 | AUTHZ-02, TEN-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Unauthorized fields, object access, and admin gate |
| TEN-03 | Provision, membership, policies and tenant lifecycle | T1 / 4 | 7 | TEN-01, AUTHZ-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Membership change, suspension and cross-tenant tests |
| TEN-04 | Scoped quotas, flags and controlled export/delete | T1 / 4 | 7,30 | TEN-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Size limits, scoped evidence and governed purge |
| ID-09 | Generic OIDC/Keycloak and auth mode policies | T1 / 5 | 5.1–5.2 | ID-03, TEN-03, INT-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | State, PKCE, nonce, wrong tenant and provider outage |
| ID-10 | TOTP, recovery codes and protected sessions | T1 / 5 | 5.6 | ID-03, SEC-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Replay, brute force and concurrent consumption |
| ID-11 | Administrator MFA and recent assurance/step-up | T1 / 5 | 5.6,5.11 | ID-10, AUTHZ-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | MFA bypass and recovery boundary |
| ID-12 | External linking, provisioning and logout | T1 / 5 | 5.2–5.3 | ID-09 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Link proof, stable identity, JIT, logout and replay |
| ID-13 | API keys, service accounts and trusted external M2M | T1 / 5 | 5,9 | ID-09, AUTHZ-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Scope, token type, expiry and immediate revocation |
| SEC-02 | Vault managed reference and blind-index rotation | T1 / 5 | 23 | DB-08, SEC-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Real Vault lifecycle, key rotation and outage |
| CACHE-01 | Redis cache provider and tenant namespaces | T1 / 6 | 10 | TEN-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Tenant-specific keying and multi-process agreement |
| CACHE-02 | Invalidation, TTL, stampede and consistency | T1 / 6 | 10 | CACHE-01, DB-07 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Stale privileges denied and bounded fallback |
| LIM-02 | Distributed limits by route/identity/tenant/plan | T1 / 6 | 11 | LIM-01, TEN-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Multi-process budgets and retry headers |
| AUD-02 | Append-only audit integrity and signed checkpoints | T1 / 7 | 13 | AUD-01, SEC-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Tamper detection under concurrency and external anchors |
| AUD-03 | Governed audit search, export and retention | T1 / 7 | 13,30 | AUD-02, AUTHZ-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Limited read/erase privileges and redacted export |
| LOG-02 | Loki log collection and retention | T1 / 7 | 12,24 | LOG-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Real Loki ingestion and masking |
| OBS-01 | OpenTelemetry collector and distributed tracing | T1 / 7 | 24 | LOG-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Context propagation and bounded failures |
| OBS-02 | Prometheus, Grafana, alerts and cardinality | T1 / 7 | 24 | OBS-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Scrape, dashboard and alert pipeline checks |
| JOB-03 | Celery prefork, Redis broker and Beat | T1 / 8 | 18 | JOB-01, LIM-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Real workers, leases, retry exhaustion and warm shutdown |
| JOB-04 | Bounded built-in jobs, delivery replay and reconciliation | T1 / 8 | 18 | JOB-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Duplicate delivery and crash before/after effect |
| MSG-02 | SMTP notifications, template versions and delivery state | T1 / 8 | 19 | MSG-01, JOB-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Localized templates, tracking and ambiguous timeout |
| FILE-01 | Private local storage and HTTP streaming | T1 / 8 | 14,20 | AUTHZ-03, CORE-05 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Path containment, disconnect and access tests |
| FILE-02 | S3 protocol storage and MinIO reference | T1 / 8 | 20 | FILE-01 | NOT_STARTED | BLOCKED | DISABLED | NOT_ELIGIBLE | Phase 8B: reviewed and pinned MinIO build, real isolated storage contract, cross-tenant denial, signed URLs and recovery checks |
| FILE-03 | ClamAV malware scanning, quarantine and cleanup | T1 / 8 | 20 | FILE-01, JOB-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Scanner outage and interrupted upload |
| INT-03 | Connection-time outbound enforcement for OIDC discovery, JWKS and token exchange | T1 / 5 | 5.2,5.11,21.1 | CORE-08 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Trusted issuer and endpoint allowlists, verified peer and TLS checks, bounded fetches and isolated negative integration tests |
| INT-01 | Bounded outbound HTTPX policy, egress and circuit breaker | T1 / 8 | 21 | CORE-08, INT-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Connection-time address controls and provider failure tests |
| INT-02 | Signed webhooks, replay protection and durable delivery | T1 / 8 | 21 | INT-01, JOB-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Signature, timestamp, duplicate and history checks |
| OPS-02 | Linux Compose/Nginx reference and graceful drain | T1 / 9 | 25,27 | OPS-01, JOB-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Real Compose profile smoke and shutdown |
| OPS-03 | GitHub Actions, locked tools and protected release | T1 / 9 | 28 | DEV-01 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Pinned workflow, least privilege and artifact provenance |
| OPS-04 | Bandit, pip-audit, Gitleaks, Trivy, SBOM and gates | T1 / 9 | 28 | OPS-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Scanner outputs, exception expiry and SBOM |
| OPS-05 | Privacy classification, deletion and ASVS/API mapping | T1 / 9 | 30 | AUD-03, TEN-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Reviewed control mapping and governance workflows |
| OPS-06 | Backup/restore, key and object recovery | T1 / 9 | 29 | OPS-02, FILE-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Disposable restore, PITR and recorded objectives |
| OPS-07 | Operations runbooks and incident/failover drills | T1 / 9 | 29 | OPS-02, OBS-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Queue, Redis, IdP, audit/storage and failover drills |
| SEC-03 | Production key and secret lifecycle | T1 / 9 | 23,27 | SEC-02, OPS-02 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Restore, compromise, rekey and secure injection |
| DEV-03 | Project and module generator | T1 / 10 | 32 | CORE-01, OPS-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Clean-directory installs, migrations, startup and profile checks |
| DEV-04 | Reference example, API examples and Postman collection | T1 / 10 | 31–32 | DEV-03, AUTHZ-03 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Resource, field, audit and idempotency contract |
| DEV-05 | Performance and evidence across critical suites | T1 / 10 | 25–26,33 | OPS-02, DEV-04 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Recorded load, reliability, coverage and regressions |
| OPS-08 | Reference release and independent approval inputs | T1 / 10 | 36–37 | DEV-05, OPS-04, OPS-06 | NOT_STARTED | NOT_STARTED | DISABLED | NOT_ELIGIBLE | Fresh release evidence and owner gates |
| OPT-01 | MySQL/MariaDB adapter | T2 / 2 | 2,8 | DB-01 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real engine transaction and migration contract |
| OPT-02 | SQLite limited tests | T2 / 2 | 2,8 | DB-01 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Limited adapter contract; no RLS substitution |
| OPT-03 | WebAuthn/passkeys | T2 / 5 | 2,5 | ID-10 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Origin and challenge binding |
| OPT-04 | Microsoft Entra ID OIDC profile | T2 / 5 | 2,5 | ID-09 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real Entra issuer, tenant and claim tests |
| OPT-05 | Google OIDC profile | T2 / 5 | 2,5 | ID-09 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real provider issuer and claim tests |
| OPT-06 | Okta OIDC profile | T2 / 5 | 2,5 | ID-09 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real provider issuer and claim tests |
| OPT-07 | Auth0 OIDC profile | T2 / 5 | 2,5 | ID-09 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real provider issuer and claim tests |
| OPT-08 | GitHub OAuth profile | T2 / 5 | 2,5 | ID-09 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real OAuth flow and stable account identity |
| OPT-09 | Legacy credentials | T2 / 3 | 2,5 | ID-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Explicit migration and downgrade prevention |
| OPT-10 | Phone verification | T2 / 3 | 2,5 | ID-06 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Selected provider proof and policy boundary |
| OPT-11 | CAPTCHA | T2 / 3 | 2,5 | SEC-01 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Provider contract and fail policy |
| OPT-12 | Anomaly or risk detection | T2 / 3 | 2,5 | SEC-01 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Privacy and policy verification |
| OPT-13 | RabbitMQ broker | T2 / 8 | 2,18 | JOB-03 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real broker lifecycle and replay behavior |
| OPT-14 | Microsoft Graph mail | T2 / 8 | 2,19 | MSG-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real Graph mail and retry behavior |
| OPT-15 | Amazon SES | T2 / 8 | 2,19 | MSG-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real provider IAM and delivery |
| OPT-16 | SendGrid | T2 / 8 | 2,19 | MSG-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real adapter delivery and security |
| OPT-17 | Azure Blob | T2 / 8 | 2,20 | FILE-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real object authorization and lifecycle |
| OPT-18 | AWS S3 vendor profile | T2 / 8 | 2,20 | FILE-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real IAM, storage and tenancy tests |
| OPT-19 | AWS Secrets Manager/KMS | T2 / 5 | 2,23 | SEC-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real identities, key boundaries and failure |
| OPT-20 | Azure Key Vault | T2 / 5 | 2,23 | SEC-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real identities, key boundaries and failure |
| OPT-21 | Azure Pipelines | T2 / 9 | 2,28 | OPS-03 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Locked and protected pipeline gates |
| OPT-22 | Alternative telemetry sinks | T2 / 7 | 2,12,24 | OBS-01 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real signal sink and privacy budget |
| OPT-23 | systemd | T2 / 9 | 2,27 | OPS-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Real process isolation and shutdown |
| OPT-24 | Local database administration UI | T2 / 9 | 27,31 | OPS-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Only opt-in development profile, private access |
| EXT-01 | Oracle | T3 / 2 | 2,8 | DB-01 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document engine adapter contract and isolation gaps |
| EXT-02 | SQL Server | T3 / 2 | 2,8 | DB-01 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document engine adapter contract and isolation gaps |
| EXT-03 | Schema per tenant | T3 / 4 | 2,7 | TEN-03 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document schema routing and pooled isolation plan |
| EXT-04 | Database per tenant | T3 / 4 | 2,7 | TEN-03 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document connection routing and lifecycle plan |
| EXT-05 | SAML via broker | T3 / 5 | 2,5 | ID-09 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document trusted assertions and assertion replay test plan |
| EXT-06 | SCIM | T3 / 5 | 2,5 | ID-12 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document provisioning authorization and idempotent deprovisioning |
| EXT-07 | SMS delivery | T3 / 8 | 2,19 | MSG-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document provider and assurance limits |
| EXT-08 | Push delivery | T3 / 8 | 2,19 | MSG-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document destination and credential lifecycle |
| EXT-09 | Kubernetes | T3 / 9 | 2,27 | OPS-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document deployment/drain test plan |
| EXT-10 | AWS infrastructure | T3 / 9 | 2,27 | OPS-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document deployment and identity integration plan |
| EXT-11 | Azure infrastructure | T3 / 9 | 2,27 | OPS-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document deployment and identity integration plan |
| EXT-12 | WORM audit archive | T3 / 7 | 2,13 | AUD-02 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document retention lock, access and restore |
| EXT-13 | Administrative impersonation | T3 / 5 | 2,6 | AUTHZ-03, ID-11 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document assurance, scoped 15-minute access and explicit audit |
| EXT-14 | WebSocket endpoints | T3 / 8 | 2,14 | ID-03, TEN-03 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document Origin, revocation, bounds and disconnect checks |
| EXT-15 | SSE endpoints | T3 / 8 | 2,14 | ID-03, TEN-03 | DEFERRED | NOT_APPLICABLE | DISABLED | NOT_ELIGIBLE | Document long-lived authorization and backpressure checks |
