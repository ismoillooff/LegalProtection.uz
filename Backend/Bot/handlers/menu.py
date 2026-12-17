"""Inline main-menu callbacks (TZ §8.2, §14)."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from asgiref.sync import sync_to_async

from apps.cases.selectors import list_user_cases
from apps.users import services as user_services
from apps.users.services import TelegramIdentity
from Bot import texts
from Bot.keyboards import inline
from Bot.states import NewCase

router = Router(name="menu")


async def _get_user(callback: CallbackQuery):
    u = callback.from_user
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


@router.callback_query(F.data == inline.MENU_MAIN)
async def show_main(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(texts.MAIN_MENU, reply_markup=inline.main_menu())
    await callback.answer()


@router.callback_query(F.data == inline.MENU_NEW_CASE)
async def new_case(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(NewCase.waiting_message)
    await callback.message.answer(texts.NEW_CASE_PROMPT)
    await callback.answer()


@router.callback_query(F.data == inline.MENU_MY_CASES)
async def my_cases(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    user = await _get_user(callback)
    cases = await sync_to_async(list_user_cases)(user)
    if not cases:
        await callback.message.edit_text(texts.MY_CASES_EMPTY, reply_markup=inline.back_to_main())
    else:
        await callback.message.edit_text(texts.MY_CASES_TITLE, reply_markup=inline.cases_list(cases))
    await callback.answer()


@router.callback_query(F.data == inline.MENU_PAYMENTS)
async def payments(callback: CallbackQuery) -> None:
    from apps.payments.models import Payment
    from apps.payments.providers import click, payme

    user = await _get_user(callback)
    pending_payments = await sync_to_async(list)(
        Payment.objects.select_related("case", "case__user")
        .filter(case__user=user, status=Payment.Status.PENDING)
        .order_by("-created_at")[:10]
    )
    if not pending_payments:
        await callback.message.edit_text(texts.PAYMENTS_EMPTY, reply_markup=inline.back_to_main())
        await callback.answer()
        return

    items = [(payment, payme.build_url(payment), click.build_url(payment)) for payment in pending_payments]
    await callback.message.edit_text(texts.PAYMENTS_TITLE, reply_markup=inline.payments_list(items))
    await callback.answer()


@router.callback_query(F.data == inline.MENU_CONTACT)
async def contact(callback: CallbackQuery) -> None:
    await callback.message.edit_text(texts.CONTACT_INFO, reply_markup=inline.back_to_main())
    await callback.answer()


@router.callback_query(F.data == inline.MENU_HELP)
async def help_section(callback: CallbackQuery) -> None:
    await callback.message.edit_text(texts.HELP_TEXT, reply_markup=inline.back_to_main())
    await callback.answer()


@router.callback_query(F.data.startswith("case:detail:"))
async def case_detail(callback: CallbackQuery) -> None:
    case_id = int(callback.data.rsplit(":", 1)[1])
    await callback.message.edit_text(
        f"Case #{case_id}", reply_markup=inline.case_detail(case_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("case:add_message:"))
async def case_add_message(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(NewCase.waiting_message)
    await callback.message.answer(texts.NEW_CASE_PROMPT)
    await callback.answer()


@router.callback_query(F.data.startswith("case:status:"))
async def case_status(callback: CallbackQuery) -> None:
    from apps.cases.models import Case

    case_id = int(callback.data.rsplit(":", 1)[1])
    case = await sync_to_async(Case.objects.filter(pk=case_id).first)()
    status = case.get_status_display() if case else "—"
    await callback.answer(f"Status: {status}", show_alert=True)
