# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Registry of long-running background services started after plugins are loaded."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Awaitable, Callable

LOGS = logging.getLogger("haikx.services")


@dataclass
class Service:
    name: str
    factory: Callable[[], Awaitable[None]]
    task: asyncio.Task | None = field(default=None, repr=False)
    restarts: int = 0


_services: dict[str, Service] = {}


def register_service(name: str, factory: Callable[[], Awaitable[None]]) -> None:
    _services[name] = Service(name, factory)


def services() -> list[Service]:
    return list(_services.values())


async def _supervise(service: Service) -> None:
    while True:
        try:
            await service.factory()
            return
        except asyncio.CancelledError:
            raise
        except Exception as er:
            service.restarts += 1
            LOGS.exception("سرویس %s متوقف شد و دوباره اجرا می‌شود: %s", service.name, er)
            await asyncio.sleep(min(300, 5 * service.restarts))


async def start_services() -> None:
    for service in _services.values():
        if service.task is None or service.task.done():
            service.task = asyncio.get_event_loop().create_task(_supervise(service))
            LOGS.info("سرویس %s اجرا شد.", service.name)


async def stop_services() -> None:
    for service in _services.values():
        if service.task and not service.task.done():
            service.task.cancel()
