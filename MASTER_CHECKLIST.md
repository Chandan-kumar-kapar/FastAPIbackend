# Master checklist

| Phase | Gate | Status |
|---|---|---|
| 0 | Requirements inventory, design, threat model, schema/roles, compatibility, staged verification and handoff | ACCEPTED (run 20261209T073635.363784Z) |
| 1A | App factory, configuration, provider rejection, lifecycle, bounded health and dependency direction | VERIFIED, review pending |
| 1B | Middleware, security headers, error contracts and initial container | NOT_STARTED |
| 2 | PostgreSQL roles and RLS, migration graph, durable audit/outbox/idempotency and bootstrap | NOT_STARTED |
| 3 | Secure local account/password flows, revocable sessions, audited recovery and required limiter | NOT_STARTED |
| 4 | Resource and field authorization, tenant isolation, pooled/direct negative checks | NOT_STARTED |
| 5 | Admin MFA, TOTP and recovery, managed keys, OIDC linking, API keys and external M2M | NOT_STARTED |
| 6 | Redis cache safety, invalidation, traffic budgets and outage policy | NOT_STARTED |
| 7 | Durable audit integrity, protected exports, logs, metrics and tracing | NOT_STARTED |
| 8 | Real worker/Beat, SMTP, storage/scanning and webhook policies | NOT_STARTED |
| 9 | Reference deployment, CI, supply chain, backup restore and operations | NOT_STARTED |
| 10 | Generator, example module, performance and release evidence | NOT_STARTED |

Requirement-level statuses and evidence expectations are in REQUIREMENTS_TRACEABILITY.md.
T2 and T3 are DEFERRED. A phase can be marked ACCEPTED only after user approval.
