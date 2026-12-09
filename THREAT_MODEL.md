# Threat model

Assets include session and credential state, tenant data, documents, managed keys, audit
evidence, deployment artifacts and recovery copies. Assume hostile clients and file
content, compromised tenant accounts, untrusted DNS and remote services, partial failures
and duplicate deliveries. The edge, runtime SQL roles, migration and key authorities,
worker broker, providers, CI and telemetry are separate trust boundaries. Host compromise,
arbitrary SQL execution under a runtime role, privileged database access and compromised
managed keys require separate containment and incident response.

| Risk | Control and required verification |
|---|---|
| Credential stuffing and enumeration | Neutral public responses, Argon2id with bounded concurrency and benchmarked work factor, Redis limits per operation, account, IP and tenant, dummy verification. Verify disabled, deleted, unverified and SSO-only users, neutral response and limiter failure. |
| Session theft or token confusion | Asymmetric JWT, explicit algorithm/type/issuer/audience/time/key allowlists, live account/session/membership and assurance. Exercise revocation, replay, concurrent refresh, invalid claims and old/new keys. |
| Recovery, MFA and federation abuse | Atomic purpose-bound expiring challenges. OIDC authorization code and PKCE S256, state, nonce, exact callback, issuer and subject. Link only with authenticated proof or governed enterprise mapping. Atomic TOTP/recovery consumption. Verify replay, linking, wrong provider, step-up and mandatory admin MFA. |
| Tenant escape or confused deputy | Verified membership, current policy, resource scope, RLS and composite FKs. Enforce field allowlists and bounded delegation. Verify direct SQL, pool reuse, stale cache/replica and escalation. |
| Browser and proxy abuse | Exact hosts/origins, trusted proxies, secure HttpOnly cookies, SameSite and CSRF token plus origin checks for cookie mutations. Exercise forged forwarding, cross-site calls and error responses. |
| Injection or resource exhaustion | Parameterization, query/operator allowlists, bounded queries/bodies/decompression and concurrency. Verify unsafe inputs and DDL/TRUNCATE/elevated role denial under runtime SQL identities. |
| Unsafe outbound destinations | Enforce approved IP at connection time with verified SNI and certificate, HTTPS/port allowlists, bounded bytes/time and validated redirects that strip cross-origin credentials. Verify against isolated fixtures and defensive address-policy cases. |
| Hostile uploads | Private quarantine, tenant-bound opaque keys, checksum and verified scanner state. Exercise cross-tenant access, interruption, scanner outage and cleanup. |
| Log and audit compromise | Allowlist structured fields. Commit mandatory audit with mutations and record denials independently. Append-only writer, governed retention, external signed checkpoints. Verify concurrency, rollback, redaction and integrity. |
| Queue/replay ambiguity | Use opaque IDs, durable uniqueness, leased/fenced claims and valid provider deduplication. Verify duplicate dispatch, crash windows and cross-tenant replay. |
| Supply chain and recovery | Review lock, action SHAs, image digests, SBOM and provenance; isolate CI privileges. Encrypt separate backups and rehearse recovery. Independent security review gates production. |

## Binding and rotation

Fetch current primary state for protected requests. Lock the refresh family, check
expiration and consumption, replace the digest atomically and audit rotation. Reuse
revokes the family with durable evidence before returning failure. Two concurrent
refreshes have one winner whose result can be revoked by the loser detecting reuse.
Define the authorization linearization point for admitted work. Revalidate sensitive
writes at the transaction boundary. Production administrator login stays disabled
until tested MFA and step-up are available.

Use distinct managed signing, encryption, token-digest and blind-index key purposes.
Bind encryption context to tenant, record, field and schema version. Where equality
lookup is required, use versioned keyed indexes on normalized values. Document equality
leakage and dual-write/dual-read rotation with uniqueness preserved. Recoverable
secrets must stay out of logs and broker messages. Mail uses encrypted expiring delivery
material. API keys display once and persist only a digest, scope and expiration.

| Dependency loss | Decision |
|---|---|
| Primary database | Readiness fails and protected/mutating operations return 503. |
| Redis security limiter | Sensitive routes return 503. Optional object cache bypasses to bounded authoritative reads. |
| Mandatory audit | Roll back associated mutations; record denials independently and alert on evidence loss. |
| IdP or key service | Fail dependent issuance. Verification keys use strict policy-bounded cache lifetimes. Local logout remains independent of IdP. |
| Mail or broker | Preserve pending state, bound retries and escalate mandatory delivery failure. |
| Scanner | Keep objects quarantined. |
| Telemetry collector | Retain bounded redacted operational logs; mandatory audit stays independent. |

Classify public, internal, restricted personal and secret data. Minimize identity
attributes, restrict and audit export and deletion, isolate production data and preserve
incident evidence under a governed retention schedule. Map identity, access, validation,
cryptography and logging to OWASP ASVS families and API Security risks. Phase 9 adds
versioned control IDs and deployment evidence. Policy owners must approve retention,
recovery objectives, visibility of personal data and any regulated deployment needs.

## Reference authentication flow

```mermaid
sequenceDiagram
  participant C as Client
  participant I as Identity service
  participant R as Redis security limiter
  participant P as PostgreSQL primary
  participant K as Trusted OIDC provider
  C->>I: Login or authorize
  I->>R: Enforce applicable budgets
  alt Local account
    I->>P: Lookup credential and current membership
    I->>I: Verify password with bounded Argon2id work
  else Federated account
    I-->>C: Redirect with scoped state and PKCE
    C->>K: Authorize at configured issuer
    K-->>C: Callback with code
    C->>I: Submit correlated callback
    I->>K: Exchange code and validate provider proof
    I->>P: Resolve issuer/subject and tenant membership
  end
  opt Additional factor required
    I-->>C: Issue expiring provisional challenge
    C->>I: Submit second factor
    I->>P: Consume challenge and factor atomically
  end
  I->>P: Commit session, refresh digest and required audit
  I-->>C: Issue session-bound access and refresh credentials
```

LOCAL_ONLY accepts local methods, SSO_ONLY requires configured federation and rejects
local credential enrollment and reset, and HYBRID enables only explicitly eligible
methods. A tenant can further restrict methods. Provider assertions are verified
before membership mapping. Local session revocation remains available independently
of OIDC logout. Browser sessions use secure cookies and CSRF controls. Mobile clients
use secure OS storage and the system browser. External M2M tokens use separate
audience, issuer and service-account policy.
