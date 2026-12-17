"""Lawyer replies inside a forum topic -> routed back to the case owner (TZ §8.5)."""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.types import Message
from asgiref.sync import sync_to_async

from apps.cases.selectors import get_case_by_thread
from Bot.services import routing
from Bot.services.message_utils import is_command, is_internal_note

logger = logging.getLogger("bot.group")
router = Router(name="group")
# Only messages inside a topic of a group/supergroup, that are real replies.
router.message.filter(F.chat.type.in_({"group", "supergroup"}), F.message_thread_id.is_not(None))


@router.message()
async def handle_topic_message(message: Message) -> None:
    # Never echo the bot's own messages back to the user (TZ §8.5).
    if message.from_user is None or message.from_user.is_bot:
        return
    # Internal commands and #internal notes stay in the group.
    if is_command(message) or is_internal_note(message):
        return

    case = await sync_to_async(get_case_by_thread)(message.chat.id, message.message_thread_id)
    if case is None:
        logger.warning("no case for thread_id=%s in chat=%s", message.message_thread_id, message.chat.id)
        return

    try:
        await routing.send_group_reply_to_user(case, message)
    except Exception:
        logger.exception("failed to deliver lawyer reply for case #%s", case.pk)
