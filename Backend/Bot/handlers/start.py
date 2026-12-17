"""/start and phone-collection flow (TZ §8.1)."""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Contact, Message
from asgiref.sync import sync_to_async
from django.conf import settings

from apps.users import services as user_services
from apps.users.services import TelegramIdentity
from Bot import texts
from Bot.access import is_admin, is_private_admin
from Bot.keyboards.inline import admin_panel
from Bot.keyboards.reply import contact_request_keyboard, remove_keyboard
from Bot.states import Onboarding

logger = logging.getLogger("bot.start")
router = Router(name="start")
router.message.filter(F.chat.type == "private")


def _identity(message: Message) -> TelegramIdentity:
    u = message.from_user
    return TelegramIdentity(
        telegram_id=u.id,
        username=u.username,
        first_name=u.first_name,
        last_name=u.last_name,
        language_code=u.language_code,
    )


@router.message(CommandStart())
async def handle_start(message: Message, state: FSMContext) -> None:
    await state.clear()

    # Admins can switch private-chat mode with /test and /admin. In admin mode
    # they see the panel; in test mode they go through the normal client flow.
    if await sync_to_async(is_private_admin)(message.from_user.id):
        logger.info("admin started bot: telegram_id=%s", message.from_user.id)
        await message.answer(texts.ADMIN_PANEL, reply_markup=admin_panel())
        return

    await _show_user_entry(message, state)


@router.message(Command("test"))
async def handle_test_mode(message: Message, state: FSMContext) -> None:
    await state.clear()
    if is_admin(message.from_user.id):
        user, _ = await sync_to_async(user_services.get_or_create_user_from_telegram)(_identity(message))
        await sync_to_async(user_services.set_private_admin_mode)(user, False)
        await message.answer(texts.ADMIN_TEST_MODE_ENABLED)
    await _show_user_entry(message, state)


@router.message(Command("admin"))
async def handle_admin_mode(message: Message, state: FSMContext) -> None:
    await state.clear()
    if not is_admin(message.from_user.id):
        await message.answer(texts.ADMIN_ONLY)
        return
    user, _ = await sync_to_async(user_services.get_or_create_user_from_telegram)(_identity(message))
    await sync_to_async(user_services.set_private_admin_mode)(user, True)
    logger.info("admin mode enabled: telegram_id=%s", message.from_user.id)
    await message.answer(texts.ADMIN_MODE_ENABLED)
    await message.answer(texts.ADMIN_PANEL, reply_markup=admin_panel())


async def _show_user_entry(message: Message, state: FSMContext) -> None:
    user, created = await sync_to_async(user_services.get_or_create_user_from_telegram)(_identity(message))
    await sync_to_async(user_services.touch_last_seen)(user)
    logger.info("user started bot: telegram_id=%s created=%s", user.telegram_id, created)

    if user.is_blocked:
        await message.answer(texts.USER_BLOCKED_NOTICE)
        return

    if user.phone_number and user.is_phone_verified:
        await message.answer(texts.CHAT_READY)
        return

    await state.set_state(Onboarding.waiting_phone)
    if settings.USE_CONTACT_REQUEST:
        await message.answer(texts.WELCOME, reply_markup=contact_request_keyboard())
    else:
        await message.answer(texts.WELCOME)
        await message.answer(texts.ASK_PHONE_MANUAL)


@router.message(Onboarding.waiting_phone, F.contact)
async def handle_contact(message: Message, state: FSMContext) -> None:
    contact: Contact = message.contact
    # The contact must belong to the sender (TZ §8.1.6).
    if contact.user_id and contact.user_id != message.from_user.id:
        await message.answer(texts.PHONE_NOT_OWN)
        return
    phone = user_services.normalize_phone(contact.phone_number)
    if not phone:
        await message.answer(texts.PHONE_INVALID)
        return
    await _save_phone_and_greet(message, state, phone, verified=True)


@router.message(Onboarding.waiting_phone, F.text)
async def handle_manual_phone(message: Message, state: FSMContext) -> None:
    phone = user_services.normalize_phone(message.text)
    if not phone:
        await message.answer(texts.PHONE_INVALID)
        return
    # Manually typed numbers are stored but not marked as verified.
    await _save_phone_and_greet(message, state, phone, verified=False)


@router.message(Onboarding.waiting_phone)
async def handle_phone_other(message: Message) -> None:
    await message.answer(texts.ASK_PHONE_MANUAL)


async def _save_phone_and_greet(message: Message, state: FSMContext, phone: str, *, verified: bool) -> None:
    user, _ = await sync_to_async(user_services.get_or_create_user_from_telegram)(_identity(message))
    await sync_to_async(user_services.update_phone_number)(user, phone, verified)
    logger.info("phone collected: telegram_id=%s verified=%s", user.telegram_id, verified)

    # Remove the temporary contact-request keyboard and invite the user to chat.
    # No inline menu: the user just writes and messages go straight to the group.
    await message.answer(texts.PHONE_SAVED, reply_markup=remove_keyboard())
    await state.clear()
    await message.answer(texts.CHAT_READY)
