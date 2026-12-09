"""FastAPI composition root."""

from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager

from fastapi import FastAPI

from app.api.health import health_router
from app.core.capabilities import validate_provider_selection
from app.core.lifecycle import ReadinessCheck, ResourceFactory, Runtime
from app.core.settings import Settings, load_settings


def create_app(
    settings: Settings | None = None,
    *,
    resources: tuple[ResourceFactory, ...] = (),
    readiness_checks: tuple[ReadinessCheck, ...] = (),
) -> FastAPI:
    config = load_settings() if settings is None else settings
    config.require_available_profile()
    validate_provider_selection(config.providers)
    runtime = Runtime(config.readiness_timeout_seconds, readiness_checks)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        async with AsyncExitStack() as stack:
            for resource in resources:
                await stack.enter_async_context(resource())
            runtime.started = True
            try:
                yield
            finally:
                runtime.started = False

    app = FastAPI(
        title=config.name,
        lifespan=lifespan,
        openapi_url=None,
        docs_url=None,
        redoc_url=None,
    )
    app.include_router(health_router(runtime))
    return app
