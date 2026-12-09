# Testing and evidence

From the checkout, use Python 3.12.14 and uv 0.13.9. On a restricted filesystem set
UV_CACHE_DIR to a writable path. The gate passes an explicit, ignored
.cache/pip-audit directory to pip-audit. Use a writable PIP_CACHE_DIR as well when
the local pip cache is read-only.

```sh
uv sync --locked --all-groups
python3 scripts/verify_phase0.py
```

The gate manifest is verification/phase_0.json. It specifies named required cases,
services, exact commands and scope exclusions. Each invocation writes a unique
UTC-stamped subdirectory under verification/phase_0 with one log per command, JUnit,
a dependency audit and result.json. Keep failed results and never reuse a run ID.
The runner fails if a required command fails, a required named case is missing or
non-passing, if the JUnit suite totals disagree with its cases, or if audit evidence
is missing or incomplete. The independent installed inventory and the advisory
report must agree by normalized name and exact version with zero skips. Audit
coverage is limited to this interpreter and its installed packages, using the
selected advisory source.

The result records command arguments and exit codes, test counts, advisory counts,
interpreter and platform, the lockfile hash, Git identity and a hash of the list of
source file paths and SHA-256 values. It also records evidence paths and hashes for
later validation. The input snapshot excludes generated run artifacts and lists all
included files. Read PHASE_HANDOFF.md for the current accepted working boundary.
Keep secrets out of logs, evidence artifacts and repository configuration.

Later phases add their own manifests and JUnit, coverage and redacted service evidence.
See IMPLEMENTATION_PLAN.md for per-subphase behaviors, services and exit checks.
Use PostgreSQL/Redis and the selected providers for real integration tests. The
Phase 0 ASGI probe lives entirely in tests. It checks dependency compatibility and
does not start a deployed framework service.

## Phase 1A

Run make doctor and make verify-phase PHASE=1A from the checkout. The latter uses the
original Phase 0 manifest and verification/phase_1a.json. It requires exactly the
registered passing cases in each JUnit and checks coverage on the app and its
settings, capability and lifecycle modules. Results under verification/phase_1a
include the current file hashes and nested Phase 0 regression artifacts. Those
regression results do not replace the independently accepted Phase 0 run.

The two narrow call-arg type exceptions cover Pydantic Settings' runtime-supported
_env_file override, which its generated mypy signature does not expose.
