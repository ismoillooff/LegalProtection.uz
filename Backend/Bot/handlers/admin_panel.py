"""Admin control panel (private chat, admins only).

- 💵 To'lov miqdorini kiritish: enter an amount, get a confirmation with the value.
- 👥 Foydalanuvchilar: list users, block/unblock, add/subtract balance.
"""
from __future__ import annotations

import logging
import re

from aiogram import F, Router
from aiogram.filters import BaseFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from asgiref.sync import sync_to_async

from apps.users import services as user_services
from Bot import texts
from Bot.access import is_private_admin
from Bot.keyboards import inline
from Bot.services.routing import format_amount
from Bot.states import AdminPanel

logger = logging.getLogger("bot.admin_panel")


class IsAdmin(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        return await sync_to_async(is_private_admin)(event.from_user.id if event.from_user else None)


router = Router(name="admin_panel")
# Every handler here is admin-only; private chat for messages.
router.message.filter(IsAdmin(), F.chat.type == "private")
router.callback_query.filter(IsAdmin())


def parse_amount(text: str | None) -> int | None:
    digits = re.sub(r"[^\d]", "", text or "")
    if not digits or int(digits) <= 0:
        return None
    return int(digits)


# --- Panel navigation ------------------------------------------------------
@router.callback_query(F.data == inline.ADMIN_HOME)
async def show_home(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(texts.ADMIN_PANEL, reply_markup=inline.admin_panel())
    await callback.answer()


# --- Enter payment amount (standalone confirmation) ------------------------
@router.callback_query(F.data == inline.ADMIN_ENTER_AMOUNT)
async def ask_amount(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminPanel.waiting_amount)
    await callback.message.answer(texts.PAYMENT_ASK_AMOUNT)
    await callback.answer()


@router.message(AdminPanel.waiting_amount)
async def receive_amount(message: Message, state: FSMContext) -> None:
    amount = parse_amount(message.text)
    if amount is None:
        await message.answer(texts.PAYMENT_AMOUNT_INVALID)
        return
    await state.clear()
    await message.answer(
        texts.ADMIN_AMOUNT_SAVED.format(amount=format_amount(amount)),
        reply_markup=inline.admin_panel(),
    )


# --- Users management ------------------------------------------------------
@router.callback_query(F.data == inline.ADMIN_USERS)
async def list_users(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    users = await sync_to_async(user_services.list_recent_users)(15)
    if not users:
        await callback.message.edit_text(texts.ADMIN_USERS_EMPTY, reply_markup=inline.admin_panel())
    else:
        await callback.message.edit_text(texts.ADMIN_USERS_TITLE, reply_markup=inline.admin_users_list(users))
    await callback.answer()


async def _show_user(callback: CallbackQuery, user) -> None:
    await callback.message.edit_text(texts.admin_user_card(user), reply_markup=inline.admin_user_detail(user))


@router.callback_query(F.data.startswith("admin:user:"))
async def user_action(callback: CallbackQuery, state: FSMContext) -> None:
    parts = callback.data.split(":")  # admin:user:<pk> OR admin:user:<action>:<pk>
    if len(parts) == 3:
        user = await sync_to_async(user_services.get_user_by_pk)(int(parts[2]))
        if user is None:
            await callback.answer(texts.ADMIN_USER_NOT_FOUND, show_alert=True)
            return
        await _show_user(callback, user)
        await callback.answer()
        return

    action, pk = parts[2], int(parts[3])
    user = await sync_to_async(user_services.get_user_by_pk)(pk)
    if user is None:
        await callback.answer(texts.ADMIN_USER_NOT_FOUND, show_alert=True)
        return

    if action == "block":
        await sync_to_async(user_services.mark_user_blocked)(user, True)
        await _show_user(callback, user)
        await callback.answer("Bloklandi 🚫")
    elif action == "unblock":
        await sync_to_async(user_services.mark_user_blocked)(user, False)
        await _show_user(callback, user)
        await callback.answer("Blokdan chiqarildi ✅")
    elif action == "addbal":
        await state.set_state(AdminPanel.waiting_balance_add)
        await state.update_data(user_pk=pk)
        await callback.message.answer(texts.ADMIN_ASK_ADD_AMOUNT)
        await callback.answer()
    elif action == "subbal":
        await state.set_state(AdminPanel.waiting_balance_sub)
        await state.update_data(user_pk=pk)
        await callback.message.answer(texts.ADMIN_ASK_SUB_AMOUNT)
        await callback.answer()


async def _apply_balance(message: Message, state: FSMContext, sign: int) -> None:
    amount = parse_amount(message.text)
    if amount is None:
        await message.answer(texts.PAYMENT_AMOUNT_INVALID)
        return
    data = await state.get_data()
    await state.clear()
    user = await sync_to_async(user_services.get_user_by_pk)(data.get("user_pk"))
    if user is None:
        await message.answer(texts.ADMIN_USER_NOT_FOUND)
        return
    user = await sync_to_async(user_services.adjust_balance)(user, sign * amount)
    logger.info("balance adjusted: user=%s delta=%s new=%s", user.telegram_id, sign * amount, user.balance)
    await message.answer(texts.admin_user_card(user), reply_markup=inline.admin_user_detail(user))


@router.message(AdminPanel.waiting_balance_add)
async def receive_balance_add(message: Message, state: FSMContext) -> None:
    await _apply_balance(message, state, +1)


@router.message(AdminPanel.waiting_balance_sub)
async def receive_balance_sub(message: Message, state: FSMContext) -> None:
    await _apply_balance(message, state, -1)
