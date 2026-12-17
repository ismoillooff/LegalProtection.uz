"""Lawyer/admin commands, usable only inside a case topic (TZ §13).

These never reach the user. They operate on the case bound to the topic the
command was typed in.
"""
from __future__ import annotations

import html
import logging
from decimal import Decimal, InvalidOperation

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message
from asgiref.sync import sync_to_async

from apps.cases import services as case_services
from apps.cases.models import Case, CaseStatus
from apps.cases.selectors import get_case_by_thread
from apps.payments import services as payment_services
from Bot.services import gemini, routing

logger = logging.getLogger("bot.admin")
router = Router(name="admin_commands")
router.message.filter(F.chat.type.in_({"group", "supergroup"}), F.message_thread_id.is_not(None))


async def _case_for(message: Message) -> Case | None:
    case = await sync_to_async(get_case_by_thread)(message.chat.id, message.message_thread_id)
    if case is None:
        await message.reply("Bu topic uchun case topilmadi.")
    return case


@router.message(Command("close"))
async def cmd_close(message: Message) -> None:
    case = await _case_for(message)
    if not case:
        return
    await sync_to_async(case_services.close_case)(case)
    await message.reply(f"✅ Case #{case.pk} yopildi.")
    # Notify the user that their case was closed.
    try:
        from Bot import texts

        await routing.send_text_to_user(case.user.telegram_id, texts.CASE_CLOSED_NOTICE)
    except Exception:
        logger.exception("could not notify user about closed case #%s", case.pk)


@router.message(Command("status"))
async def cmd_status(message: Message, command: Command) -> None:
    case = await _case_for(message)
    if not case:
        return
    arg = (command.args or "").strip()
    valid = {c.value for c in CaseStatus}
    if arg not in valid:
        await message.reply(f"Status noto'g'ri. Mavjud: {', '.join(sorted(valid))}")
        return
    await sync_to_async(case_services.set_case_status)(case, arg)
    await message.reply(f"Case #{case.pk} status: {arg}")


@router.message(Command("summary"))
async def cmd_summary(message: Message) -> None:
    case = await _case_for(message)
    if not case:
        return
    text = case.first_message_text or ""
    analysis = await gemini.analyze_case(text)
    if analysis is None:
        await message.reply("AI summary hozircha mavjud emas (GEMINI_API_KEY sozlanmagan yoki xatolik).")
        return
    await sync_to_async(case_services.set_summary)(
        case, analysis.summary, category_raw=analysis.raw, category=analysis.category
    )
    await message.reply(gemini.format_internal_note(analysis))


@router.message(Command("price"))
async def cmd_price(message: Message, command: Command) -> None:
    case = await _case_for(message)
    if not case:
        return
    try:
        amount = Decimal((command.args or "").strip())
    except (InvalidOperation, TypeError):
        await message.reply("Foydalanish: /price 100000")
        return
    payment = await sync_to_async(payment_services.create_pending_payment)(case, amount)
    await sync_to_async(case_services.set_case_status)(case, CaseStatus.WAITING_PAYMENT)
    await message.reply(f"💳 To'lov yaratildi: #{payment.pk} — {amount} UZS (pending).")


@router.message(Command("user"))
async def cmd_user(message: Message) -> None:
    case = await _case_for(message)
    if not case:
        return
    user = case.user
    lines = [
        "<b>👤 User ma'lumotlari</b>",
        f"Ism: {html.escape(user.display_name)}",
        f"Username: @{html.escape(user.username)}" if user.username else "Username: —",
        f"Telefon: {html.escape(user.phone_number or '—')}",
        f"Telegram ID: <code>{user.telegram_id}</code>",
        f"Tasdiqlangan: {'ha' if user.is_phone_verified else 'yoq'}",
    ]
    await message.reply("\n".join(lines))
