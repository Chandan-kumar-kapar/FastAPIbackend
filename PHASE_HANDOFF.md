# Phase handoff

Phase 0 was independently accepted for run 20261209T073635.363784Z and snapshot
59e43389b2fb934925f06ad07416f58fd95955eb14b70ccc6bfdc4cf4c28961c.
All 24 inputs and the run artifacts matched before Phase 1A edits. The original
report remains the acceptance evidence. PHASE_0_REVIEW.md records acceptance.

## Phase 1A scope

CORE-01 through CORE-04 and DEV-01 cover the factory, immutable settings, startup
capability validation, per-instance lifespan, health checks, dependency direction
and developer verification. Local branch work is based on Phase 0 commit
76d35d334102cb50456a0473ed5f901d327b3017. Phase 1A changes remain in the working tree.
Run 20261209T094623.029536Z predates the Phase 0 commit and retains its recorded null
Git HEAD. The gate records per-file SHA-256 inputs and the aggregate snapshot. The lockfile and pinned
tools are inherited from Phase 0. No services or migrations are required.

## Verification

Use make doctor and make verify-phase PHASE=1A. The latter executes all nine
commands in the unchanged Phase 0 manifest and the Phase 1A checks. The newest
result.json under verification/phase_1a holds source identity, commands/exit codes,
JUnit case counts, coverage, audit reconciliation and artifact hashes. Each run
has its own directory. Its two JUnit reports redact the machine hostname.

Readiness depends on successfully initialized resources and asynchronous probes
that yield to the event loop, propagate cancellation and release resources in cleanup.
One monotonic deadline covers all probes in a request. Successful results at or after
the deadline are discarded, even if the timeout callback has not run or a probe
suppresses cancellation. A new healthy request can recover. A blocking probe can
still delay its response because the event loop cannot preempt synchronous work.
The gate tests both late success paths, request cancellation, independent application
lifespans and valid finite coverage rates. The health surface accepts local, development and testing profiles.
Deployment profiles and provider selections fail closed. The runtime has no database
or identity features. MinIO is unverified until Phase 8B.

## Review boundary

Stop at the Phase 1A verification gate for user review. Phase 1B requires separate
authorization. No external deployment, database state or migration was verified.
