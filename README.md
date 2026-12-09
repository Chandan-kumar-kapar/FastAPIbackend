# fastapi-enterprise-starter

A staged reference design for a reusable FastAPI backend. The first milestone establishes
the architecture, security model, database design and repeatable toolchain.

- [Architecture](ARCHITECTURE.md)
- [Implementation plan](IMPLEMENTATION_PLAN.md)
- [Capability matrix](CAPABILITY_MATRIX.md)
- [Current phase and verification](PHASE_HANDOFF.md)

Phase 0 is independently accepted. Phase 1A provides a health-only local runtime.

```sh
uv sync --locked
uv run --locked uvicorn app.factory:create_app --factory --host 127.0.0.1 --port 3000
```

The four GET probes return a minimal status and Cache-Control: no-store. Liveness
reports that HTTP can respond. Startup changes to 200 after resources are acquired.
Readiness and its /health alias return 503 until startup completes, when a mandatory
probe fails or times out, and while another readiness probe sequence is in progress.
All async probes share one deadline per request. Each probe must cooperate with
cancellation and avoid blocking the event loop.

| Setting | Behavior |
|---|---|
| APP_ENV | local by default. development and testing are also available. qa, uat, staging and production fail configuration validation in this phase. |
| APP_NAME | Display name for the app instance. |
| APP_READINESS_TIMEOUT_SECONDS | Total readiness probe budget, default 0.25 seconds and at most 5 seconds. |
| APP_PROVIDERS | JSON array of capability IDs. An empty array is the only supported selection in Phase 1A. Unknown, unavailable and unbound selections fail closed. |

The factory reads process environment settings by default. Call load_settings with
an explicit env_file in local or development and pass the returned settings to
create_app to use dotenv. Environment values take precedence. A dotenv file cannot
change the effective profile.

Use make doctor to check the pinned tools and make verify-phase PHASE=1A for the
gate and the Phase 0 regressions. See [Testing](TESTING.md).
