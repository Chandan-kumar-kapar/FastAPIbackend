# Database design

PostgreSQL is the reference datastore. The logical design below precedes physical
migrations. Single-tenant deployments still provision a tenant and use the same context,
constraints and policies. Global principals are mapped to tenants through memberships.
Platform-wide tables have an explicit classification and narrower grants.

```mermaid
erDiagram
  USERS ||--o{ TENANT_MEMBERSHIPS : joins
  TENANTS ||--o{ TENANT_MEMBERSHIPS : owns
  TENANT_MEMBERSHIPS ||--o{ USER_SESSIONS : admits
  USER_SESSIONS ||--o{ REFRESH_FAMILIES : binds
  REFRESH_FAMILIES ||--o{ REFRESH_TOKENS : rotates
  USERS ||--o| USER_PROFILES : has
  USERS ||--o{ RECOVERY_CODES : holds
  USERS ||--o{ PASSKEY_CREDENTIALS : may_register
  USERS ||--o{ USER_IDENTITIES : links
  USERS ||--o{ USER_CREDENTIALS : authenticates
  USERS ||--o{ MFA_METHODS : enrolls
  TENANTS ||--o{ ROLES : defines
  ROLES ||--o{ ROLE_PERMISSIONS : grants
  PERMISSIONS ||--o{ ROLE_PERMISSIONS : scopes
  TENANT_MEMBERSHIPS ||--o{ USER_ROLES : receives
  ROLES ||--o{ USER_ROLES : assigned
  TENANTS ||--o{ SERVICE_ACCOUNTS : owns
  SERVICE_ACCOUNTS ||--o{ API_KEYS : uses
  TENANTS ||--o{ AUDIT_EVENTS : retains
  TENANTS ||--o{ OUTBOX_EVENTS : emits
  TENANTS ||--o{ IDEMPOTENCY_RECORDS : deduplicates
  TENANTS ||--o{ FILE_METADATA : stores
  TENANTS ||--o| TENANT_SETTINGS : configures
  TENANTS ||--o{ AUTHORIZATION_POLICIES : governs
  TENANTS ||--o{ IDENTITY_PROVIDERS : trusts
  TENANT_MEMBERSHIPS ||--o{ VERIFICATION_TOKENS : verifies
  TENANT_MEMBERSHIPS ||--o{ PASSWORD_RESET_TOKENS : recovers
  TENANT_MEMBERSHIPS o|--o{ LOGIN_ATTEMPTS : may_identify
  TENANT_MEMBERSHIPS ||--o{ MFA_CHALLENGES : answers
  USER_SESSIONS o|--o{ MFA_CHALLENGES : may_step_up
  MFA_METHODS o|--o{ MFA_CHALLENGES : may_verify
  SERVICE_ACCOUNTS ||--o{ SERVICE_ACCOUNT_SCOPES : receives
  PERMISSIONS ||--o{ SERVICE_ACCOUNT_SCOPES : defines
  TENANTS ||--o{ SECURITY_EVENTS : records
  TENANTS ||--o{ NOTIFICATION_TEMPLATES : customizes
  NOTIFICATION_TEMPLATES ||--o{ NOTIFICATION_DELIVERIES : renders
  TENANTS ||--o{ WEBHOOK_SUBSCRIPTIONS : subscribes
  WEBHOOK_SUBSCRIPTIONS ||--o{ WEBHOOK_DELIVERIES : targets
  PLATFORM_EVENTS
  PLATFORM_IDEMPOTENCY
  BOOTSTRAP_MARKERS
```

## Schema inventory

Every entity row uses a UUID key unless a composite or singleton key is stated. Tenant
entities (T) add a non-null tenant_id UUID FK to tenants and normally use
(tenant_id, id) as PK. Every reference
from T to T includes tenant_id; tenant-owned associations use both scoped keys in their
FKs and composite uniqueness constraints. G identifies explicitly global tables. All
timestamps are timestamptz UTC, counters and byte sizes are bigint, enums use validated
text with CHECK constraints, documents use versioned jsonb, and ciphertext/digests use
bytea with separate key IDs. Entity rows include created_at. Mutable rows also carry
updated_at and version for optimistic updates where needed. Lifecycle state and nullable
timestamps use explicit checks. Indexes below supplement PK/unique indexes and all
operational FK paths will be reviewed for index coverage at migration time.

Retention codes are proposed defaults pending governance approval. A = account or
tenant lifetime, then policy-controlled purge following export/delete/hold checks.
S = security artifact, expires on its policy deadline with only necessary evidence
retained afterward. E = evidence retention schedule, separate privileged purge after
incident/legal-hold checks. D = operational delivery state, purge only after terminal
status and reconciliation window. R = active reference data retained until superseded
or retired. Encrypted fields use AEAD or Vault Transit with purpose and context binding.
No plaintext password, bearer token or recovery code is persisted.

| Table | Scope / phase | Fields and references beyond common fields | Unique keys and additional indexes | Sensitivity / retention |
|---|---|---|---|---|
| users | G / 2 | username_norm text, email_cipher, email_blind, email_key_id, state, identity_version, verified_at, deleted_at | permanent normalized username uniqueness and active email partial unique index, state/created scan | encrypted email, blind index / A |
| user_credentials | G / 2 | user_id UUID to users, scheme text, password_phc text, revoked_at | one active credential/user, user/history | Argon2id PHC / A |
| user_profiles | G / 3 | user_id PK/FK, display_name text, locale text, personal_cipher, key_id | user PK | restricted profile, encrypt recoverable private fields / A |
| user_identities | G / 5 | user_id, issuer text, subject text, linked_at, disabled_at | permanent (issuer, subject) unique, user index | restricted identifiers / A plus tombstone |
| tenants | G / 2 | slug text, state, policy_version, deleted_at | reserved slug unique, state index | internal / A |
| tenant_memberships | T / 2 | tenant_id to tenants, user_id to users, state, authz_version | unique tenant/user, user/tenant lookup | personal relationship / A |
| tenant_settings | T / 4 | tenant_id PK/FK, flags/quota/auth_policy jsonb, policy_version | tenant PK | policy and secret references / R |
| user_sessions | T / 2 | membership_id, auth_method, assurance, session_version, step_up_until, idle_until, absolute_until, revoked_at | membership/revoked, expiry indexes | sensitive metadata, minimized user agent/IP / S |
| refresh_families | T / 2 | session_id, revoked_at, expires_at | session/family, expiry | token lineage metadata / S |
| refresh_tokens | T / 2 | family_id, digest, digest_key_id, generation, used_at, expires_at | digest unique, family/generation unique, expiry | digest / S |
| verification_tokens | T / 3 | membership_id, purpose, context_digest, token_digest, key_id, used_at, expires_at | scoped digest unique, membership/purpose/expiry | keyed digests for verification, magic-link and OTP purposes / S |
| password_reset_tokens | T / 3 | membership_id, context_digest, token_digest, key_id, used_at, expires_at | scoped digest unique, expiry | digests / S |
| login_attempts | T / 3 | optional membership_id, risk_identifier_hmac, action, outcome, expires_at | tenant/action/created, expiry | pseudonymized security metadata / E |
| mfa_methods | G / 5 | user_id, kind, seed_cipher, enc_key_id, last_counter, enabled_at, retired_at | user/kind/active | encrypted TOTP seed / A |
| mfa_challenges | T / 5 | membership_id, optional session_id and method_id, purpose, context_digest, attempts, consumed_at, expires_at | membership/purpose, expiry | digests / S |
| recovery_codes | G / 5 | user_id, batch_id UUID, code_digest, key_id, consumed_at | user/batch/code unique | digests / S |
| passkey_credentials | G / T2 | user_id, credential_id bytea, public_key bytea, signature_count, disabled_at | credential unique, user/active | restricted public metadata / A |
| permissions | G / 2 | code text, operation text, resource_type text, protected boolean | immutable code unique | policy catalog / R |
| roles | T / 2 | code text, reserved boolean, optional parent_role_id, policy_version | unique tenant/code, parent FK index | policy catalog / R |
| role_permissions | T / 2 | role_id, permission_id to permissions | PK tenant/role/permission, reverse lookup | policy catalog / R |
| user_roles | T / 4 | membership_id, role_id, granted_by_membership_id, expires_at | PK tenant/membership/role, expiry | policy metadata / A |
| authorization_policies | T / 4 | resource_type, operation, effect, rule jsonb, policy_version, priority | type/operation/priority, version | allowlisted policy DSL / R |
| identity_providers | T / 5 | issuer, client_id, config jsonb, secret_ref, enabled, version | tenant/issuer/client unique | trusted configuration / R |
| service_accounts | T / 5 | external_client_id, provider_id, state, last_used_at, owner_membership_id | provider/client unique, owner lookup | restricted identity / A |
| api_keys | T / 5 | service_account_id, lookup_id UUID, digest, key_id, scopes jsonb, expires_at, revoked_at | lookup ID unique, account/state | digest only / S |
| service_account_scopes | T / 5 | service_account_id, permission_id | PK tenant/service-account/permission, reverse index | policy metadata / A |
| audit_events | T / 2 | actor and effective actor IDs, target/type, action, result, allowlisted changes jsonb, version; phase 7 stream sequence, prev/hash and checkpoint link | actor/time, resource/time, per-stream sequence unique | minimize PII, no secrets / E |
| security_events | T / 2 | optional actor ID, correlation_id UUID, event type, outcome, reason, masked attributes jsonb | event/time, actor/time | redacted evidence / E |
| platform_events | G / 2 | action, outcome, correlation_id, actor_id nullable, sanitized attributes | action/time | pre-tenant denial and controlled platform ops / E |
| outbox_events | T / 2 | event_type, schema_version, opaque aggregate ID, allowlisted payload jsonb, state, lease_until, fencing_token UUID, available_at, published_at | state/available, unresolved claims | no plaintext secrets / D |
| idempotency_records | T / 2 | principal_type and non-null principal ID, method, operation, key_digest, request_digest, fence, lease, state, optional response_cipher and key_id, expires_at | unique scope/method/operation/key, expiry/state | encrypted/minimized replay / D |
| platform_idempotency | G / 2 | same logical fields for deliberately approved global operations | non-null principal scope and unique operation/key | same encryption policy / D |
| bootstrap_markers | G / 2 | migration-linked data name, version, applied_at | name/version unique | operational metadata / R |
| notification_templates | T / 3 | purpose, locale, version, subject and body templates text | purpose/locale/version unique | no embedded credentials / R |
| notification_deliveries | T / 3 | template_id, optional membership_id, provider/status, delivery_cipher and key_id, event_id, expires_at, attempts | event/purpose unique, state/expiry | short-lived encrypted recipient/material / D |
| file_metadata | T / 8 | owner_membership_id, object_key, display_name, mime_type, checksum, bytes, scan_state, storage_state, expires_at | tenant/object unique, state/expiry | private metadata, separate object encryption / A |
| webhook_subscriptions | T / 8 | destination, secret_ref, event_filter, state, config_version | destination/config checks and state index | restrict credentials to vault / A |
| webhook_deliveries | T / 8 | subscription_id, event_id, attempts, state, next_attempt_at, provider_status | subscription/event unique, state/next attempt | sanitized outcomes / D |

Membership-independent tenant events retain historical actor identifiers under the
evidence retention policy, with null for system actors. Permanent external identity and
reserved username/slug tombstones prevent reassignment. Active normalized email reuse needs
fresh proof, revoked old sessions and transaction-safe partial uniqueness. Restore
conflicts return 409. Preserve the reserved normalized username and external subject
when deleting personal fields. Define Unicode normalization explicitly and avoid
provider-specific email rewriting. Retain used refresh digests through the point
at which the family can no longer authorize or refresh. This preserves reuse
detection after individual token expiry. Blind-index rotation preserves uniqueness during dual-version backfill.
Maximum page size and sort/filter allowlists are mandatory; append a unique tie-breaker,
define NULL ordering, collation and UTC ranges.

## Roles and policy inventory

| Role | Effective permissions |
|---|---|
| Owner | NOLOGIN schema/table owner. Never available to runtime. |
| Migrator | Dedicated login can assume owner under release supervision. Advisory lock, reviewed migrations and migration-time invariants. |
| Bootstrap | Catalog and marker writes limited to explicit operations under a separate identity. |
| API and worker | Separate non-owner, non-superuser, NOBYPASSRLS identities. Explicit per-table grants only, no role escalation, schema CREATE, TRUNCATE, DDL or policy changes. |
| Identity lookup | Dedicated NOLOGIN definer for narrowly scoped verified claims and global credential lookup. Fixed search_path, fully qualified objects, restricted execute, minimum projection. Explicit per-role policies only on pre-context membership lookup; no generic tenant search. |
| Audit and operations | Runtime can append required evidence; restricted reader for approved queries, separate maintenance role for audited retention. Cross-tenant dispatch and export use confined claim/export interfaces, never API grants. |

All T tables (including join tables) get ENABLE and FORCE RLS and explicit USING/WITH
CHECK for allowed operations. A strict UUID validator maps missing/empty/malformed
context to NULL before comparison. Runtime has no grant on underlying partitions,
alternative unguarded views or policy-altering functions. Begin every tenant unit of
work, including reads/retries/jobs, and bind the validated tenant with parameterized
transaction-local set_config before touching tenant tables. A narrowly scoped membership
lookup establishes the tenant candidate from verified identity. Once bound, read the
session, membership and policy state from the primary under RLS and authorize before
resource access. Lock or version-check security-critical mutations in the same
transaction. Pre-context global access
must be narrowly scoped, rate limited and independently audited. Tenant selectors are
inputs to lookup, never proof. Test absent context, role grants/ownership, foreign keys,
wrong-tenant reads and writes, savepoints, reconnect, rollback, cancellation and
concurrent pool reuse under actual runtime credentials. RLS defends against missing
predicates. Arbitrary SQL at the runtime role can change its GUC and is outside that
defense, so entry points must remain parameterized and curated.

## Transactions, delivery and migrations

Authorize protected decisions, idempotency, security state and immediate reads on the
primary. Tenant-scoped idempotency binds validated canonical payload and operation to
the authenticated principal. Reauthorize replay; return 409 for in-flight and 422 for
mismatch. Exclude one-time secret responses, lease long-running work with fencing, and
reconcile before reclaiming ambiguous effects. Short successful mutations commit domain
state, mandatory audit, outbox and safe completion together. Record failed decisions in
a separate bounded transaction. Default completed replay window is 24 hours, subject
to operation policy. Outbox claims use concurrency-safe leasing and durable event IDs.

Use one Alembic head, advisory locking in a single release job and expand/backfill/
contract changes for rolling deployments. Verify clean install, upgrade from previous
verified state, drift, safe rollback and tested forward recovery for irreversible
changes. Migrations precede idempotent bootstrap. Demo seeding requires both a local,
development or test profile and explicit opt-in. No default admin credentials.
