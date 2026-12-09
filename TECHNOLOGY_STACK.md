# Technology stack

Baseline CPython **3.12.14** on Linux x86_64, uv **0.13.9**. The project supports
the Python constraint >=3.12,<3.13 and pins the tested patch in .python-version.
Linux/arm64, other OSes and other interpreter patches have no verification evidence.
Use the Python runtime image digest from reference-pins.json and the same patch in
future CI. CI installs the exact uv release. Frozen commands use uv sync --locked
and uv run --locked.

| Role | Selected versions | Phase 0 evidence |
|---|---|---|
| API | FastAPI 0.166.0, Starlette 1.10.0, Pydantic 2.14.4, settings 2.16.4, Uvicorn 0.56.0, HTTPX 0.29.0 | Resolved, installed, ASGI validation probe |
| Database | SQLAlchemy 2.0.59, asyncpg 0.32.0, psycopg 3.3.10, Alembic 1.20.1; PostgreSQL 17.6 | Resolved Python group and registry digest; database integration begins in Phase 2 |
| Identity/security | argon2-cffi 25.1.0, Authlib 1.9.11, cryptography 51.0.1, PyOTP 2.12.4; Keycloak 26.4.7 and Vault 1.21.4 | Resolved Python group and registry digests |
| Queue/traffic | Redis 8.2.1, redis-py 8.2.0, Celery 5.7.0 prefork | Resolved Celery Redis extra; real runtime checks in later phases |
| Delivery/storage | aiosmtplib 5.1.3, boto3 1.44.21, Mailpit 1.27.8, ClamAV 1.4.3 | Resolved Python group and registry digests; MinIO source pin requires build/review |
| Signals | OpenTelemetry API/SDK/OTLP HTTP 1.46.1, Prometheus client 0.26.0 | Resolved Python group; individual backend image digests in reference-pins.json |
| Development | pytest 9.2.0, pytest-asyncio 1.5.0, Ruff 0.17.6, mypy 2.4.1, coverage 7.18.0, Hypothesis 6.170.35, Testcontainers 4.15.0, pip-audit 2.10.1 | Resolved Python group; remaining exact direct pins in pyproject.toml |
| Deployment and CI | Nginx 1.28.2, reviewed digest candidates for scanners and commit SHAs for GitHub Actions | Registry and Git metadata resolution only |

The complete lockfile SHA-256 is
`b398eece7f02509a7addfeafe362bc73ca21a6b0f700e166af29e8ab70464b61`.
Direct dependency pins are exact, including packaging 26.3 required by the locked
Celery/Kombu combination. Frozen installation verifies the selected artifacts against
the lock. The Phase 1 image installs core dependencies only. Later production
components opt into only their required groups. The development environment can
exercise the entire baseline with all groups enabled. Image tags and action aliases
are labels for review; consume the recorded digests and SHAs. Re-review fixes,
advisories, compatibility and provenance before introducing a pin to any running
service or CI workflow.

## MinIO storage gate

**Unverified. Phase 8B / FILE-02** is the first phase that requires a live MinIO check.
The Phase 0 manifest requires no live services. Docker Hub returned an image access
error and Quay returned HTTP 401 for the legacy candidates. MinIO upstream documents
source-only distribution. The existing source tag, commit and Go builder digest
identify inputs for evaluation. No MinIO image has been built or tested here.

For 8B, review source provenance, license, maintenance and advisories. Build in an
isolated environment from the recorded commit and reviewed pinned builder with
upstream Go module checksums enabled. Record the resulting image digest, SBOM and
scan output. Run the real S3 contract with private tenant prefixes, cross-tenant
denial, signed URL expiry, stream interruption/reconciliation and scanner quarantine
under the Phase 8B manifest. An unsuitable source or unresolved security finding
keeps FILE-02 blocked and requires a separate architecture decision before changing
the reference provider. The Phase 0 review preserves MinIO.

## Primary references

- [CPython 3.12.14 source version](https://github.com/python/cpython/blob/v3.12.14/Include/patchlevel.h)
- [uv 0.13.9 release metadata](https://pypi.org/project/uv/0.13.9/) and [project sync semantics](https://github.com/astral-sh/uv/blob/0.13.9/docs/concepts/projects/sync.md)
- [Starlette 1.10.0 middleware](https://github.com/Kludex/starlette/blob/1.10.0/docs/middleware.md)
- [PostgreSQL 17.6 policy source documentation](https://github.com/postgres/postgres/blob/REL_17_6/doc/src/sgml/ddl.sgml) and [PostgreSQL 17 configuration functions](https://www.postgresql.org/docs/17/functions-admin.html)
- [SQLAlchemy 2.0.59 AsyncIO](https://github.com/sqlalchemy/sqlalchemy/blob/rel_2_0_59/doc/build/orm/extensions/asyncio.rst)
- [Celery 5.7.0 tasks](https://github.com/celery/celery/blob/v5.7.0/docs/userguide/tasks.rst) and [workers](https://github.com/celery/celery/blob/v5.7.0/docs/userguide/workers.rst)
- [Pydantic 2.14.4 configuration](https://github.com/pydantic/pydantic/blob/v2.14.4/docs/api/config.md)
- [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- [MinIO pinned release README](https://github.com/minio/minio/blob/RELEASE.2025-10-15T17-29-55Z/README.md)
