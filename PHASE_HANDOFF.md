# Phase handoff

Independent review and user acceptance are pending. The checkout is on branch work
with an unborn HEAD. See PHASE_0_REVIEW.md for the V2 §38 reconciliation.
The durable source identity for verification is the per-run file hash inventory,
because there is no commit. The current outcome is the newest result.json under
verification/phase_0. Baseline source and registry metadata are retained in the
20261209T071738Z-baseline directory. See TECHNOLOGY_STACK.md for Python, uv, component
pins and lock hash. No migration graph or service revision exists in Phase 0.

## Scope and decisions

PLAN-01 through PLAN-03 cover the architecture and threat model, logical schema and
role plan, exact toolchain and dependency pins, provider matrix, implementation plan
and evidence gate. The reference pattern is a modular monolith with an async API
and separate synchronous workers, PostgreSQL RLS, durable audit, outbox, and replay
records. Runtime feature implementation begins in Phase 1. All optional adapters are
deferred.

## Verification and risks

Run python3 scripts/verify_phase0.py using Python 3.12.14 and uv 0.13.9. A prior run
failed because the default pip-audit cache was read-only. The gate uses an explicit,
ignored .cache/pip-audit directory and retains the original failure. It records
locked sync, installed consistency and inventory, lint, formatting, strict typing,
eight required planning cases and an audit reconciled to the installed inventory.
Run results contain exact commands, exit codes and artifacts. Runtime security checks, migrations, coverage,
integration and deployment tests apply when the respective code exists.

MinIO remains unverified. FILE-02 first requires live MinIO in Phase 8B.
TECHNOLOGY_STACK.md documents the registry blocker and source build, scan and
integration plan. The Phase 0 gate needs no live services. Phase 9 must refresh image
and security review, prove backup restore and validate deployment profiles in their
actual environment.
Production approval requires independent security review and owner decisions about
hosts and issuers, limits, key ownership, retention, RPO/RTO and operational response.

## Resume

Stop for independent review. Check the latest evidence and Git status. On separate
Phase 0 acceptance and Phase 1 authorization, begin 1A with the app factory, typed profiles and
capability-backed lifespan and health. Register Phase 1 tests and scope before implementation.
