"""Keep the Django DB connection healthy across long-lived bot polling.

Django only recycles stale/broken database connections at HTTP request
boundaries (the ``request_started`` / ``request_finished`` signals). The
aiogram bot has no such request cycle, so once PostgreSQL drops an idle
connection the ORM keeps handing back the dead handle and raises
``OperationalError: the connection is closed``.

This middleware calls :func:`close_old_connections` before *and* after every
update, which drops connections that exceeded ``CONN_MAX_AGE`` or became
unusable so the next query opens a fresh one.

``close_old_connections`` must run in the same thread as the ORM queries.
Handlers reach the ORM through ``sync_to_async`` (``thread_sensitive=True`` by
default), which pins all such work to one shared executor thread. Wrapping the
cleanup in ``sync_to_async`` the same way guarantees it operates on that
thread's connection rather than the event-loop thread's unused one.
"""
from __future__ import annotations

from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from asgiref.sync import sync_to_async
from django.db import close_old_connections


class DjangoConnectionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        await sync_to_async(close_old_connections)()
        try:
            return await handler(event, data)
        finally:
            await sync_to_async(close_old_connections)()
