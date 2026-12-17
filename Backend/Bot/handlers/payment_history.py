"""Private admin payment history with paginated inline navigation."""
from __future__ import annotations

import html
import logging
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from asgiref.sync import sync_to_async
from django.utils import timezone

from apps.payments.models import Payment
from Bot import texts
from Bot.access import is_private_admin
from Bot.keyboards import inline

logger = logging.getLogger("bot.payment_history")

PAGE_SIZE = 20

router = Router(name="payment_history")
router.message.filter(F.chat.type == "private")


@dataclass(frozen=True)
class PaymentPage:
    payments: list[Payment]
    page: int
    total_pages: int
    total_count: int
    was_clamped: bool


def _payment_page(requested_page: int) -> PaymentPage:
    """Return one eager-loaded page and clamp stale/out-of-range callbacks."""
    total_count = Payment.objects.count()
    total_pages = max(1, (total_count + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(max(requested_page, 0), total_pages - 1)
    start = page * PAGE_SIZE
    payments = list(
        Payment.objects.select_related("case", "case__user")
        .order_by("-created_at", "-pk")[start : start + PAGE_SIZE]
    )
    return PaymentPage(
        payments=payments,
        page=page,
        total_pages=total_pages,
        total_count=total_count,
        was_clamped=page != requested_page,
    )


def _payment_detail(payment_id: int) -> Payment | None:
    return (
        Payment.objects.select_related("case", "case__user")
        .filter(pk=payment_id)
        .first()
    )


def _money(amount: Decimal) -> str:
    if amount == amount.to_integral_value():
        return f"{int(amount):,}".replace(",", " ")
    grouped = f"{amount:,.2f}"
    return grouped.replace(",", " ")


def _datetime(value: datetime | None) -> str:
    if value is None:
        return "—"
    if timezone.is_aware(value):
        value = timezone.localtime(value)
    return value.strftime("%d.%m.%Y %H:%M:%S")


def payment_history_text(page: PaymentPage) -> str:
    if page.total_count == 0:
        return texts.ADMIN_PAYMENTS_EMPTY
    return (
        "💳 <b>To'lovlar tarixi</b>\n\n"
        f"Jami: <b>{page.total_count}</b> ta to'lov\n"
        f"Sahifa: <b>{page.page + 1}/{page.total_pages}</b>\n\n"
        "Batafsil ma'lumot uchun to'lovni tanlang:"
    )


def payment_detail_text(payment: Payment) -> str:
    case = payment.case
    customer = case.user
    provider_id = html.escape(payment.provider_transaction_id or "—")
    timezone_name = html.escape(timezone.get_current_timezone_name())
    return (
        f"💳 <b>To'lov #{payment.pk}</b>\n\n"
        f"💰 Miqdor: <b>{_money(payment.amount)} {html.escape(payment.currency)}</b>\n"
        f"📌 Holati: <b>{html.escape(payment.get_status_display())}</b> "
        f"(<code>{html.escape(payment.status)}</code>)\n"
        f"🏦 Provayder: <b>{html.escape(payment.get_provider_display())}</b> "
        f"(<code>{html.escape(payment.provider)}</code>)\n"
        f"🔗 Tranzaksiya ID: <code>{provider_id}</code>\n\n"
        "👤 <b>Mijoz</b>\n"
        f"Ism: {html.escape(customer.display_name)}\n"
        f"Telegram ID: <code>{customer.telegram_id}</code>\n"
        f"Telefon: {html.escape(customer.phone_number or '—')}\n\n"
        "📁 <b>Murojaat</b>\n"
        f"Case ID: <code>{case.pk}</code>\n"
        f"Case holati: <b>{html.escape(case.get_status_display())}</b> "
        f"(<code>{html.escape(case.status)}</code>)\n\n"
        f"🕒 <b>Vaqtlar ({timezone_name})</b>\n"
        f"Yaratilgan: {_datetime(payment.created_at)}\n"
        f"To'langan: {_datetime(payment.paid_at)}\n"
        f"Bekor qilingan: {_datetime(payment.cancelled_at)}"
    )


async def _is_allowed(event: Message | CallbackQuery) -> bool:
    user_id = event.from_user.id if event.from_user else None
    return await sync_to_async(is_private_admin)(user_id)


async def _render_page(target, requested_page: int) -> PaymentPage:
    page = await sync_to_async(_payment_page)(requested_page)
    await target.edit_text(
        payment_history_text(page),
        reply_markup=inline.admin_payment_history(
            page.payments,
            page=page.page,
            total_pages=page.total_pages,
        ),
    )
    return page


@router.message(Command("payment"))
async def payment_command(message: Message, state: FSMContext) -> None:
    """Show page one, while consuming the command for every private user."""
    if not await _is_allowed(message):
        await message.answer(texts.ADMIN_ONLY)
        return

    await state.clear()
    page = await sync_to_async(_payment_page)(0)
    await message.answer(
        payment_history_text(page),
        reply_markup=inline.admin_payment_history(
            page.payments,
            page=page.page,
            total_pages=page.total_pages,
        ),
    )


@router.callback_query(F.data.startswith(inline.PAYMENT_HISTORY_PREFIX))
async def payment_history_callback(callback: CallbackQuery, state: FSMContext) -> None:
    """Handle list/detail/no-op callbacks and acknowledge every code path."""
    answer_text: str | None = None
    show_alert = False
    try:
        chat = getattr(callback.message, "chat", None)
        if chat is None or chat.type != "private" or not await _is_allowed(callback):
            answer_text = texts.ADMIN_ONLY
            show_alert = True
            return

        parts = (callback.data or "").split(":")
        if len(parts) < 3 or parts[0] != "ph":
            answer_text = texts.ADMIN_PAYMENT_CALLBACK_INVALID
            show_alert = True
            return

        action = parts[1]
        if action == "l" and len(parts) == 3:
            requested_page = int(parts[2])
            await state.clear()
            page = await _render_page(callback.message, requested_page)
            if page.was_clamped:
                answer_text = texts.ADMIN_PAYMENT_PAGE_NOT_FOUND
            return

        if action == "d" and len(parts) == 4:
            payment_id = int(parts[2])
            page = max(0, int(parts[3]))
            payment = await sync_to_async(_payment_detail)(payment_id)
            if payment is None:
                await _render_page(callback.message, page)
                answer_text = texts.ADMIN_PAYMENT_NOT_FOUND
                show_alert = True
                return
            await callback.message.edit_text(
                payment_detail_text(payment),
                reply_markup=inline.admin_payment_detail(page),
            )
            return

        if action == "n" and len(parts) == 3:
            page = max(0, int(parts[2]))
            answer_text = f"Sahifa {page + 1}"
            return

        answer_text = texts.ADMIN_PAYMENT_CALLBACK_INVALID
        show_alert = True
    except (TypeError, ValueError, OverflowError):
        answer_text = texts.ADMIN_PAYMENT_CALLBACK_INVALID
        show_alert = True
    finally:
        # Answering in finally prevents a stuck Telegram loading spinner even
        # when an edit or database operation raises unexpectedly.
        await callback.answer(answer_text, show_alert=show_alert)
