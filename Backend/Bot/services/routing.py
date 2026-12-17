"""TelegramRoutingService — moves messages between users and forum topics.

All ORM access is wrapped with ``sync_to_async`` so these coroutines are safe
to call from the aiogram event loop. Routing decisions (which case a message
belongs to) come from the DB, so the bot keeps working across restarts (TZ §23).
"""
from __future__ import annotations

import html
import logging

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message
from asgiref.sync import sync_to_async
from django.conf import settings
from django.utils import timezone

from apps.cases import services as case_services
from apps.cases.models import Case, CaseMessage
from apps.users.models import TelegramUser
from Bot import texts
from Bot.keyboards import inline
from Bot.loader import get_bot

from .message_utils import ExtractedMessage, extract_message

logger = logging.getLogger("bot.routing")


def is_missing_topic_error(exc: Exception) -> bool:
    """True when Telegram says the saved forum topic/thread is gone or invalid."""
    if not isinstance(exc, TelegramBadRequest):
        return False
    text = str(exc).lower()
    return "message thread not found" in text or "thread not found" in text or "topic" in text and "not found" in text


async def create_forum_topic(name: str) -> int:
    """Create a forum topic in the lawyers' group and return its thread id."""
    bot = get_bot()
    topic = await bot.create_forum_topic(chat_id=settings.TELEGRAM_GROUP_CHAT_ID, name=name[:128])
    logger.info("topic created: name=%r thread_id=%s", name, topic.message_thread_id)
    return topic.message_thread_id


async def edit_forum_topic_name(case: Case, name: str) -> None:
    bot = get_bot()
    try:
        await bot.edit_forum_topic(
            chat_id=case.group_chat_id,
            message_thread_id=case.message_thread_id,
            name=name[:128],
        )
    except Exception:  # pragma: no cover - best effort cosmetic update
        logger.exception("failed to rename topic for case #%s", case.pk)


async def send_topic_info(case: Case, user: TelegramUser) -> None:
    """Post the user info card into the topic (TZ §8.3.9)."""
    bot = get_bot()
    lines = [
        "<b>👤 Yangi murojaat</b>",
        f"Ism: {html.escape(user.display_name)}",
        f"Username: @{html.escape(user.username)}" if user.username else "Username: —",
        f"Telefon: {html.escape(user.phone_number or '—')}",
        f"Telegram ID: <code>{user.telegram_id}</code>",
        f"Vaqt: {timezone.localtime(case.created_at):%Y-%m-%d %H:%M}",
        f"Case ID: #{case.pk}",
    ]
    await bot.send_message(
        chat_id=case.group_chat_id,
        message_thread_id=case.message_thread_id,
        text="\n".join(lines),
    )


async def send_text_to_topic(case: Case, text: str) -> None:
    bot = get_bot()
    await bot.send_message(
        chat_id=case.group_chat_id,
        message_thread_id=case.message_thread_id,
        text=text,
    )


async def send_text_to_user(user_chat_id: int, text: str, reply_markup=None) -> None:
    bot = get_bot()
    await bot.send_message(chat_id=user_chat_id, text=text, reply_markup=reply_markup)


async def _persist_message(
    case: Case,
    *,
    sender_type: str,
    chat_id: int,
    message: Message,
    extracted: ExtractedMessage,
    thread_id: int | None,
) -> None:
    await sync_to_async(case_services.save_case_message)(
        case,
        sender_type=sender_type,
        telegram_chat_id=chat_id,
        telegram_user_id=message.from_user.id if message.from_user else None,
        telegram_message_id=message.message_id,
        message_thread_id=thread_id,
        message_type=extracted.message_type,
        text=extracted.text,
        file_id=extracted.file_id,
        caption=extracted.caption,
        raw_update=message.model_dump(mode="json", exclude_none=True),
    )


def format_amount(amount) -> str:
    """Render an amount with space thousands separators, e.g. 100000 -> '100 000'."""
    return f"{int(amount):,}".replace(",", " ")


async def send_user_message_to_topic(case: Case, message: Message) -> None:
    """Copy a user's message into the case topic and persist it.

    A '💳 To'lovga yo'naltirish' button is attached so staff can start a
    payment request straight from the message (TZ next-phase payments).
    """
    bot = get_bot()
    extracted = extract_message(message)
    await bot.copy_message(
        chat_id=case.group_chat_id,
        from_chat_id=message.chat.id,
        message_id=message.message_id,
        message_thread_id=case.message_thread_id,
        reply_markup=inline.topic_payment_button(case.pk),
    )
    await _persist_message(
        case,
        sender_type=CaseMessage.SenderType.USER,
        chat_id=message.chat.id,
        message=message,
        extracted=extracted,
        thread_id=case.message_thread_id,
    )
    logger.info("routed user->group case=%s", case.pk)


async def send_payment_request_to_user(case: Case, payment) -> None:
    """Send the user a single message: explanation + real Payme/Click link buttons."""
    from apps.payments.providers import click, payme

    bot = get_bot()
    keyboard = inline.user_payment_request(payme.build_url(payment), click.build_url(payment))
    text = texts.payment_request_text(format_amount(payment.amount))
    if keyboard is None:
        text += "\n\n⚠️ To'lov tizimi hali sozlanmagan."
    await bot.send_message(chat_id=case.user.telegram_id, text=text, reply_markup=keyboard)
    logger.info("payment request sent: case=%s payment=%s amount=%s", case.pk, payment.pk, payment.amount)


async def send_group_reply_to_user(case: Case, message: Message) -> None:
    """Copy a lawyer's topic reply to the case owner and persist it."""
    bot = get_bot()
    extracted = extract_message(message)
    await bot.copy_message(
        chat_id=case.user.telegram_id,
        from_chat_id=message.chat.id,
        message_id=message.message_id,
    )
    await _persist_message(
        case,
        sender_type=CaseMessage.SenderType.LAWYER,
        chat_id=message.chat.id,
        message=message,
        extracted=extracted,
        thread_id=case.message_thread_id,
    )
    logger.info("routed group->user case=%s", case.pk)
