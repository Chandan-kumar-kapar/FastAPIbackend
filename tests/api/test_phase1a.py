"""Required Phase 1A startup, health and architecture contracts."""

import ast
import asyncio
import json
import sys
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import anyio
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.core import capabilities
from app.core.capabilities import CapabilitySelectionError
from app.core.settings import ConfigurationError, Profile, Settings, load_settings
from app.factory import create_app
from scripts.verify_phase1a import inspect_coverage

ROOT = Path(__file__).resolve().parents[2]


@asynccontextmanager
async def app_client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            yield client


@pytest.mark.asyncio
async def test_factory_starts_only_health_routes() -> None:
    app = create_app(Settings())
    async with app_client(app) as client:
        assert set(app.openapi()["paths"]) == {
            "/health",
            "/health/live",
            "/health/ready",
            "/health/startup",
        }
        for path in ("/health", "/health/live", "/health/ready", "/health/startup"):
            response = await client.get(path)
            assert response.status_code == 200
            assert response.json()["status"] in {"live", "ready", "started"}
            assert response.headers["cache-control"] == "no-store"


@pytest.mark.asyncio
async def test_profile_parsing_and_deployment_profiles_fail_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for profile in ("local", "development", "testing"):
        monkeypatch.setenv("APP_ENV", profile)
        async with app_client(create_app()) as client:
            assert (await client.get("/health/startup")).status_code == 200
    for profile in ("qa", "uat", "staging", "production"):
        monkeypatch.setenv("APP_ENV", profile)
        with pytest.raises(ConfigurationError, match="unavailable"):
            create_app()
    monkeypatch.setenv("APP_ENV", "typo")
    with pytest.raises(ConfigurationError, match="Invalid app settings"):
        create_app()
    monkeypatch.setenv("APP_ENV", "testing")
    for invalid in ("0", "nan", "9"):
        monkeypatch.setenv("APP_READINESS_TIMEOUT_SECONDS", invalid)
        with pytest.raises(ConfigurationError, match="Invalid app settings"):
            create_app()


def test_local_dotenv_is_explicit_and_cannot_change_profile(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "local")
    dotenv = tmp_path / ".env"
    dotenv.write_text("APP_NAME=dotenv-name\n")
    assert load_settings().name == "fastapi-enterprise-starter"
    assert load_settings(env_file=dotenv).name == "dotenv-name"
    monkeypatch.setenv("APP_NAME", "process-name")
    assert load_settings(env_file=dotenv).name == "process-name"
    monkeypatch.setenv("APP_ENV", "testing")
    with pytest.raises(ConfigurationError, match="dotenv"):
        load_settings(env_file=dotenv)
    monkeypatch.delenv("APP_ENV")
    dotenv.write_text("APP_ENV=development\n")
    with pytest.raises(ConfigurationError, match="profile"):
        load_settings(env_file=dotenv)


def test_rejects_unknown_and_unavailable_providers(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("APP_PROVIDERS", '["unknown"]')
    with pytest.raises(CapabilitySelectionError, match="Unknown capability"):
        create_app()
    for capability in ("DB-01", "FILE-02", "OPT-02"):
        with pytest.raises(CapabilitySelectionError, match="unavailable"):
            create_app(Settings(providers=(capability,)))

    inventory = tmp_path / "capabilities.json"
    monkeypatch.setattr(capabilities, "INVENTORY", inventory)
    with pytest.raises(CapabilitySelectionError, match="unavailable or invalid"):
        create_app(Settings())
    inventory.write_text("[]")
    with pytest.raises(CapabilitySelectionError, match="empty"):
        create_app(Settings())

    eligible = {
        "id": "DB-01",
        "enabled": True,
        "implementation": "IMPLEMENTED",
        "verification": "VERIFIED",
        "deployment": "ELIGIBLE",
    }
    inventory.write_text(json.dumps([eligible]))
    with pytest.raises(CapabilitySelectionError, match="unavailable in this runtime"):
        create_app(Settings(providers=("DB-01",)))


@pytest.mark.asyncio
async def test_per_instance_lifespan_and_shutdown() -> None:
    events: list[str] = []

    @asynccontextmanager
    async def resource() -> AsyncIterator[None]:
        events.append("open")
        try:
            yield
        finally:
            events.append("close")

    first = create_app(Settings(env=Profile.TESTING), resources=(resource,))
    second = create_app(Settings(env=Profile.TESTING))
    async with (
        app_client(first) as client,
        AsyncClient(transport=ASGITransport(app=second), base_url="http://test") as other,
    ):
        assert events == ["open"]
        assert (await client.get("/health/startup")).status_code == 200
        assert (await other.get("/health/ready")).status_code == 503
        assert (await client.get("/health/ready")).status_code == 200
        async with second.router.lifespan_context(second):
            assert (await other.get("/health/ready")).status_code == 200
            assert (await client.get("/health/ready")).status_code == 200
        assert (await other.get("/health/ready")).status_code == 503
        assert (await client.get("/health/ready")).status_code == 200
    assert events == ["open", "close"]
    # Without a lifespan, HTTP liveness can respond but traffic readiness must fail.
    async with AsyncClient(transport=ASGITransport(app=first), base_url="http://test") as dormant:
        response = await dormant.get("/health/ready")
    assert response.status_code == 503
    async with app_client(first) as client:
        assert (await client.get("/health/ready")).status_code == 200
    assert events == ["open", "close", "open", "close"]


@pytest.mark.asyncio
async def test_startup_failure_cleans_up_acquired_resources() -> None:
    events: list[str] = []

    @asynccontextmanager
    async def resource() -> AsyncIterator[None]:
        try:
            yield
        finally:
            events.append("cleaned")

    @asynccontextmanager
    async def broken_resource() -> AsyncIterator[None]:
        if not events:
            raise RuntimeError("dependency unavailable")
        yield

    app = create_app(Settings(), resources=(resource, broken_resource))
    with pytest.raises(RuntimeError, match="dependency unavailable"):
        async with app_client(app):
            pytest.fail("Startup must fail")
    assert events == ["cleaned"]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as dormant:
        assert (await dormant.get("/health/startup")).status_code == 503


@pytest.mark.asyncio
async def test_readiness_failure_and_recovery_keep_liveness_independent() -> None:
    mode = "ready"

    async def probe() -> bool:
        if mode == "error":
            raise RuntimeError("test private endpoint")
        return mode == "ready"

    app = create_app(Settings(), readiness_checks=(probe,))
    async with app_client(app) as client:
        assert (await client.get("/health/ready")).status_code == 200
        for failed_mode in ("false", "error"):
            mode = failed_mode
            assert (await client.get("/health/live")).status_code == 200
            assert (await client.get("/health/startup")).status_code == 200
            response = await client.get("/health/ready")
            assert response.status_code == 503
            assert response.json() == {"status": "not_ready"}
        mode = "ready"
        assert (await client.get("/health/ready")).status_code == 200


@pytest.mark.asyncio
async def test_readiness_timeout_cancels_probe() -> None:
    cancelled: list[bool] = []

    async def slow_probe() -> bool:
        try:
            await anyio.sleep_forever()
        finally:
            cancelled.append(True)
        return True

    app = create_app(Settings(readiness_timeout_seconds=0.02), readiness_checks=(slow_probe,))
    async with app_client(app) as client:
        assert (await client.get("/health/ready")).status_code == 503
        assert cancelled == [True]
        assert (await client.get("/health/live")).status_code == 200


@pytest.mark.asyncio
async def test_readiness_rejects_late_success_and_recovers() -> None:
    slow = True
    calls: list[str] = []

    async def probe() -> bool:
        calls.append("first")
        if slow:
            # Simulate a probe that returns before the event loop can deliver the timeout.
            time.sleep(0.05)  # noqa: ASYNC251
        return True

    async def later_probe() -> bool:
        calls.append("second")
        return True

    settings = Settings(readiness_timeout_seconds=0.02)
    async with app_client(create_app(settings, readiness_checks=(probe, later_probe))) as client:
        assert (await client.get("/health/ready")).status_code == 503
        assert calls == ["first"]
        slow = False
        assert (await client.get("/health/ready")).status_code == 200
        assert calls == ["first", "first", "second"]


@pytest.mark.asyncio
async def test_readiness_discards_success_after_timeout_cancellation() -> None:
    cancelled = False

    async def probe() -> bool:
        nonlocal cancelled
        if not cancelled:
            try:
                await anyio.sleep_forever()
            except asyncio.CancelledError:
                # Simulate a provider which violates the cancellation contract.
                cancelled = True
        return True

    settings = Settings(readiness_timeout_seconds=0.02)
    async with app_client(create_app(settings, readiness_checks=(probe,))) as client:
        assert (await client.get("/health/ready")).status_code == 503
        assert cancelled
        assert (await client.get("/health/ready")).status_code == 200


@pytest.mark.asyncio
async def test_readiness_propagates_request_cancellation() -> None:
    entered = asyncio.Event()
    cleaned = asyncio.Event()

    async def probe() -> bool:
        if not cleaned.is_set():
            try:
                entered.set()
                await anyio.sleep_forever()
            finally:
                cleaned.set()
        return True

    app = create_app(Settings(readiness_timeout_seconds=5), readiness_checks=(probe,))
    async with app_client(app) as client:
        request = asyncio.create_task(client.get("/health/ready"))
        try:
            await asyncio.wait_for(entered.wait(), timeout=1)
        finally:
            request.cancel()
            with pytest.raises(asyncio.CancelledError):
                await request
        assert cleaned.is_set()
        assert (await client.get("/health/ready")).status_code == 200


@pytest.mark.asyncio
async def test_overlapping_readiness_requests_share_probe_capacity() -> None:
    entered = anyio.Event()
    release = anyio.Event()
    calls: list[bool] = []
    completed: list[int] = []

    async def probe() -> bool:
        calls.append(True)
        entered.set()
        await release.wait()
        return True

    app = create_app(Settings(), readiness_checks=(probe,))
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
        anyio.create_task_group() as tasks,
    ):

        async def check() -> None:
            completed.append((await client.get("/health/ready")).status_code)

        tasks.start_soon(check)
        with anyio.fail_after(1):
            await entered.wait()
            assert (await client.get("/health/ready")).status_code == 503
        release.set()

    assert completed == [200]
    assert calls == [True]


def test_dependency_direction() -> None:
    allowed = {
        "core": ("app.core", "pydantic", "pydantic_settings"),
        "api": ("app.core", "app.api", "fastapi", "pydantic"),
        "factory": ("app.core", "app.api", "fastapi"),
    }
    files = list((ROOT / "app").rglob("*.py"))
    assert files
    for file in files:
        layer = file.relative_to(ROOT / "app").parts[0].removesuffix(".py")
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node, ast.Import):
                imports = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                assert node.level == 0
                imports = [node.module or ""]
            else:
                continue
            for module in imports:
                if module.split(".")[0] in sys.stdlib_module_names:
                    continue
                assert any(
                    module == prefix or module.startswith(f"{prefix}.")
                    for prefix in allowed.get(layer, ())
                ), f"{file}: {module}"


def coverage_report(path: Path, app_rate: str, module_rate: str) -> None:
    path.write_text(
        f'<coverage line-rate="{app_rate}"><packages><package><classes>'
        f'<class filename="core/settings.py" line-rate="{module_rate}"/>'
        "</classes></package></packages></coverage>"
    )


def test_coverage_accepts_valid_boundary_rates(tmp_path: Path) -> None:
    report = tmp_path / "coverage.xml"
    coverage_report(report, "1", "0")
    rates, passed = inspect_coverage(report, {"app": 1.0, "settings.py": 0.0})
    assert passed
    assert rates == {"app": 1.0, "settings.py": 0.0}
    assert not inspect_coverage(report, {"settings.py": 0.9})[1]
    assert not inspect_coverage(report, {"capabilities.py": 0.0})[1]


def test_coverage_rejects_invalid_rates(tmp_path: Path) -> None:
    report = tmp_path / "coverage.xml"
    minimum = {"app": 0.8, "settings.py": 0.9}
    for invalid in ("NaN", "inf", "-inf", "-0.01", "1.01", "invalid"):
        for app_rate, module_rate in ((invalid, "1"), ("1", invalid)):
            coverage_report(report, app_rate, module_rate)
            with pytest.raises(ValueError):
                inspect_coverage(report, minimum)
    coverage_report(report, "1", "1")
    for threshold in (float("nan"), float("inf"), -0.01, 1.01, True):
        with pytest.raises(ValueError, match="Invalid coverage threshold"):
            inspect_coverage(report, {"app": threshold})
