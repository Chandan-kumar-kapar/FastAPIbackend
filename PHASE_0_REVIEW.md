# V2 §38 Phase 0 review

Scope is the FastAPIbackend checkout and Phase 0. The reviewed V2 attachment SHA-256
is 8c986386814ef84f68963cb7eace237b1b7888a3307034abe6fa4919685a4689.

| Required deliverable | Review disposition |
|---|---|
| ARCHITECTURE.md | Retained module/process boundaries and ADRs. Specified proposed ASGI wrapping and anonymous versus identity-bound checks for Phase 1B. |
| IMPLEMENTATION_PLAN.md | Retained phase numbering. Added common entry criteria, explicit Phase 0 requirement IDs and the Phase 5B outbound control prerequisite. |
| MASTER_CHECKLIST.md | Recorded the independent review boundary after the verified gate. |
| THREAT_MODEL.md | Reviewed identity, tenant, egress, audit, delivery and failure behavior. Existing controls and acceptance scenarios cover the design decisions; content retained. |
| DATABASE_DESIGN.md | Aligned reserved username uniqueness with tombstone policy, expanded logical relationships, clarified RLS context order and refresh replay evidence retention. |
| TECHNOLOGY_STACK.md | Kept the dependency pins and lock hash. Recorded MinIO as unverified and identified concrete build and service checks for Phase 8B. |
| REQUIREMENTS_TRACEABILITY.md | Made runtime enablement and deployment eligibility explicit, linked the new OIDC control, and linked Phase 0 evidence to run records. |
| CAPABILITY_MATRIX.md | Reviewed tier and provider eligibility policy against the registry. Existing policy retained. |
| PHASE_HANDOFF.md | Recorded scope, latest evidence location, current blockers and independent review boundary. |
| AGENTS.md | Reviewed the existing checkout, authorization and evidence rules. Entry point retained. |

The gate manifest lists requirements, deliverables, non-goals, exact commands and
required tests and services. Existing passing checks remain required. New cases
verify the deliverables, reject inconsistent JUnit totals and reject dependency
reports with missing, duplicate or wrong-version entries. The audit compares
pip-audit output with a separate frozen environment inventory. The writable
audit cache is excluded from evidence and the ZIP. The run output includes command
arguments and exit codes, test/advisory counts, per-file SHA-256 values and run
artifact hashes. The checkout has no commit so the per-file inventory identifies
the verified source.

Module code, integrations, database migrations, coverage and deployment
certification belong to later phases. Phase 8B needs the MinIO resolution and real
storage verification documented in TECHNOLOGY_STACK.md. Project owners still
need to select production hosts and issuers, limit and retention values, key
ownership, deployment topology and recovery objectives. Review this phase
independently before accepting it or authorizing application implementation.

## Independent acceptance

The user independently accepted Phase 0 for run 20261209T073635.363784Z and snapshot
59e43389b2fb934925f06ad07416f58fd95955eb14b70ccc6bfdc4cf4c28961c on 2026-12-09.
Before the first Phase 1A edit, all 24 inputs, the accepted report and every
run artifact matched the recorded hashes. The original evidence remains the
acceptance record. The user authorized Phase 1A only. MinIO remains unverified
until Phase 8B.
