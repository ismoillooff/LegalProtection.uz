"""Private-chat content handler: forwards every user message to the group.

Registered LAST, this router is the catch-all for any user content in a private
chat. There is no "murojaat" flow and no inline menu — once the user has shared
a phone number, whatever they write is sent straight to the lawyers' group.

A forum topic is still opened per user behind the scenes (invisible to the user)
so that lawyer replies can be routed back; see Bot/handlers/group.py.
"""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from asgiref.sync import sync_to_async

from apps.cases import services as case_services
from apps.cases.models import CaseStatus
from apps.cases.selectors import get_active_case
from apps.payments import services as payment_services
from apps.users import services as user_services
from apps.users.services import TelegramIdentity
from Bot import texts
from Bot.access import is_private_admin
from Bot.keyboards.inline import admin_panel
from Bot.services import case_flow, routing

logger = logging.getLogger("bot.cases")
router = Router(name="cases")
# Only private chats reach this router; group content is handled elsewhere.
router.message.filter(F.chat.type == "private")


async def _resolve_user(message: Message):
    u = message.from_user
    user, _ = await sync_to_async(user_services.get_or_create_user_from_telegram)(
        TelegramIdentity(
            telegram_id=u.id,
            username=u.username,
            first_name=u.first_name,
            last_name=u.last_name,
            language_code=u.language_code,
        )
    )
    return user


async def _resend_payment_links(message: Message, case) -> bool:
    """While a case awaits payment, silently drop the user's message and re-send
    the pending payment links. Returns True if it handled the message.

    The user cannot continue the consultation until they pay: every message they
    send is deleted and the original Payme/Click buttons are re-sent.
    """
    payment = await sync_to_async(payment_services.get_pending_payment)(case)
    if payment is None:
        # Status says waiting but no pending payment exists — don't trap the
        # user; let the message forward normally.
        return False
    try:
        await message.delete()
    except Exception:
        # Bots may delete incoming private messages, but this can still fail
        # (e.g. message older than 48h). Re-sending the links is what matters.
        logger.warning("could not delete message from user %s awaiting payment", message.from_user.id)
    try:
        # payment.case is eager-loaded with its user (see get_pending_payment),
        # so building the links won't hit the DB from this async context.
        await routing.send_payment_request_to_user(payment.case, payment)
    except Exception:
        logger.exception("failed to re-send payment request for case #%s", case.pk)
    return True


async def _forward_to_group(user, message: Message, active) -> None:
    """Send the user's message to their group topic, creating it on first use.

    No confirmation or inline buttons are sent back to the user — it behaves
    like a plain chat. The lawyer's reply (via group.py) is the response.
    """
    try:
        if active is not None:
            try:
                await routing.send_user_message_to_topic(active, message)
                return
            except Exception as exc:
                if not routing.is_missing_topic_error(exc):
                    raise
                logger.warning("closing stale case #%s with missing topic", active.pk)
                await sync_to_async(case_services.close_case)(active)
        await case_flow.open_case_from_message(user, message)
    except Exception:
        logger.exception("failed to forward message for user %s", user.telegram_id)
        await message.answer(texts.GENERIC_ERROR)


@router.message()
async def forward_message(message: Message, state: FSMContext) -> None:
    """Any private message: forward it straight to the lawyers' group."""
    # Admin private messages are never forwarded — admins get the panel.
    if await sync_to_async(is_private_admin)(message.from_user.id):
        await message.answer(texts.ADMIN_PANEL, reply_markup=admin_panel())
        return
    user = await _resolve_user(message)
    if user.is_blocked:
        await message.answer(texts.USER_BLOCKED_NOTICE)
        return
    if not user.phone_number:
        # Not onboarded yet — nudge them to /start.
        await message.answer(texts.WELCOME)
        return

    await sync_to_async(user_services.touch_last_seen)(user)

    active = await sync_to_async(get_active_case)(user)
    if active is not None and active.status == CaseStatus.WAITING_PAYMENT:
        if await _resend_payment_links(message, active):
            return

    await _forward_to_group(user, message, active)
