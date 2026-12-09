"""Process-local lifecycle state and readiness checks."""

import asyncio
import logging
from collections.abc import Awaitable, Callable
from contextlib import AbstractAsyncContextManager

type ResourceFactory = Callable[[], AbstractAsyncContextManager[None]]
# Probes must yield to the event loop, propagate cancellation and release resources.
type ReadinessCheck = Callable[[], Awaitable[bool]]


class Runtime:
    def __init__(self, timeout: float, checks: tuple[ReadinessCheck, ...]) -> None:
        self.started = False
        self._timeout = timeout
        self._checks = checks
        self._checking = False

    async def is_ready(self) -> bool:
        if not self.started or self._checking:
            return False

        # One in-flight probe sequence per instance. Concurrent requests fail quickly.
        loop = asyncio.get_running_loop()
        deadline = loop.time() + self._timeout
        self._checking = True
        try:
            async with asyncio.timeout_at(deadline):
                for check in self._checks:
                    if loop.time() >= deadline or await check() is not True:
                        return False
            # A probe can return before the timer callback runs or swallow cancellation.
            return self.started and loop.time() < deadline
        except TimeoutError:
            return False
        except Exception:
            logging.getLogger(__name__).warning("A mandatory readiness check failed")
            return False
        finally:
            self._checking = False
