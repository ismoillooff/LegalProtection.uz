"""High-level orchestration for the 'new case' flow (TZ §8.3).

Keeps the handlers thin: a handler just calls :func:`open_case_from_message`.
"""
from __future__ import annotations

import logging

from aiogram.types import Message
from asgiref.sync import sync_to_async
from django.conf import settings

from apps.cases import services as case_services
from apps.cases.models import Case
from apps.users.models import TelegramUser
from Bot.services import gemini, routing
from Bot.services.message_utils import extract_message

logger = logging.getLogger("bot.case_flow")


def _default_topic_name(user: TelegramUser) -> str:
    return user.display_name


async def open_case_from_message(user: TelegramUser, message: Message) -> Case:
    """Create a topic + case from the user's first message and route it."""
    extracted = extract_message(message)
    topic_name = _default_topic_name(user)

    thread_id = await routing.create_forum_topic(topic_name)

    case = await sync_to_async(case_services.create_case_for_user)(
        user,
        topic_name=topic_name,
        group_chat_id=settings.TELEGRAM_GROUP_CHAT_ID,
        message_thread_id=thread_id,
        first_message_text=extracted.text or extracted.caption,
    )

    await routing.send_topic_info(case, user)
    await routing.send_user_message_to_topic(case, message)

    # Internal AI assist — best effort, never blocks the user flow.
    await _run_ai_assist(case, extracted.text or extracted.caption or "")
    logger.info("case opened: case=%s user=%s", case.pk, user.telegram_id)
    return case


async def _run_ai_assist(case: Case, text: str) -> None:
    analysis = await gemini.analyze_case(text)
    if analysis is None:
        return
    await sync_to_async(case_services.set_summary)(
        case,
        analysis.summary,
        category_raw=analysis.raw,
        category=analysis.category,
    )
    await routing.send_text_to_topic(case, gemini.format_internal_note(analysis))

    if analysis.topic_name:
        new_name = f"{case.user.display_name} — {analysis.topic_name}"
        await sync_to_async(case_services.update_topic_name)(case, new_name)
        await routing.edit_forum_topic_name(case, new_name)
