"""Drop any group/supergroup update that is not the configured lawyers' group.

Private chats (user <-> bot) always pass through. This enforces TZ §7/§15:
only the group whose id equals ``TELEGRAM_GROUP_CHAT_ID`` is processed.
"""
from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update
from django.conf import settings

logger = logging.getLogger("bot.middleware")


class GroupFilterMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        message = None
        if isinstance(event, Update):
            message = event.message or event.edited_message

        if message is not None and message.chat.type in {"group", "supergroup"}:
            if message.chat.id != settings.TELEGRAM_GROUP_CHAT_ID:
                logger.warning("Ignoring update from unknown group chat %s", message.chat.id)
                return None

        return await handler(event, data)
