"""Minimal HTTP contract for process, startup and traffic probes."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.lifecycle import Runtime


def probe_response(status: str, *, successful: bool = True) -> JSONResponse:
    return JSONResponse(
        {"status": status},
        status_code=200 if successful else 503,
        headers={"Cache-Control": "no-store"},
    )


def health_router(runtime: Runtime) -> APIRouter:
    router = APIRouter()

    @router.get("/health/live")
    async def live() -> JSONResponse:
        return probe_response("live")

    @router.get("/health/startup")
    async def startup() -> JSONResponse:
        if runtime.started:
            return probe_response("started")
        return probe_response("not_started", successful=False)

    @router.get("/health")
    @router.get("/health/ready")
    async def ready() -> JSONResponse:
        if await runtime.is_ready():
            return probe_response("ready")
        return probe_response("not_ready", successful=False)

    return router
