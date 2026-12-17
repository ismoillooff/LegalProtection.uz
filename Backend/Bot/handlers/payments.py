"""Payment initiation (group side).

In the group topic, each user message carries a '💳 To'lovga yo'naltirish'
button. Staff press it -> bot asks for an amount -> the client receives a single
message with an explanation and real Payme/Click payment-link buttons. Payment
confirmation is handled by the provider webhooks (apps.payments.views).
"""
from __future__ import annotations

import logging
import re

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from asgiref.sync import sync_to_async

from apps.cases import services as case_services
from apps.cases.models import Case, CaseStatus
from apps.payments import services as payment_services
from Bot import texts
from Bot.services import routing
from Bot.states import PaymentFlow

logger = logging.getLogger("bot.payments")

# Staff initiate a payment request from inside the group topic.
group_router = Router(name="payments_group")
group_router.message.filter(F.chat.type.in_({"group", "supergroup"}), F.message_thread_id.is_not(None))


@group_router.callback_query(F.data.startswith("pay:init:"))
async def start_payment(callback: CallbackQuery, state: FSMContext) -> None:
    case_id = int(callback.data.rsplit(":", 1)[1])
    await state.set_state(PaymentFlow.waiting_amount)
    await state.update_data(case_id=case_id)
    await callback.message.answer(texts.PAYMENT_ASK_AMOUNT)
    await callback.answer()


@group_router.message(PaymentFlow.waiting_amount)
async def receive_amount(message: Message, state: FSMContext) -> None:
    digits = re.sub(r"[^\d]", "", message.text or "")
    if not digits or int(digits) <= 0:
        await message.reply(texts.PAYMENT_AMOUNT_INVALID)
        return

    data = await state.get_data()
    await state.clear()
    case = await sync_to_async(Case.objects.filter(pk=data.get("case_id")).select_related("user").first)()
    if case is None:
        await message.reply("Case topilmadi.")
        return

    amount = int(digits)
    payment = await sync_to_async(payment_services.create_pending_payment)(case, amount)
    await sync_to_async(case_services.set_case_status)(case, CaseStatus.WAITING_PAYMENT)

    try:
        await routing.send_payment_request_to_user(case, payment)
    except Exception:
        logger.exception("failed to send payment request for case #%s", case.pk)
        await message.reply(texts.GENERIC_ERROR)
        return

    await message.reply(texts.PAYMENT_REQUEST_SENT.format(amount=routing.format_amount(amount)))
