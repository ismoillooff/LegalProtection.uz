"""Inline keyboards and stable callback-data constants (TZ §14)."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

# --- Stable callback-data prefixes ----------------------------------------
MENU_MAIN = "menu:main"
MENU_NEW_CASE = "menu:new_case"
MENU_MY_CASES = "menu:my_cases"
MENU_PAYMENTS = "menu:payments"
MENU_CONTACT = "menu:contact"
MENU_HELP = "menu:help"


def case_detail_cb(case_id: int) -> str:
    return f"case:detail:{case_id}"


def case_add_message_cb(case_id: int) -> str:
    return f"case:add_message:{case_id}"


def case_status_cb(case_id: int) -> str:
    return f"case:status:{case_id}"


def payment_click_cb(payment_id: int) -> str:
    return f"payment:click:{payment_id}"


def payment_payme_cb(payment_id: int) -> str:
    return f"payment:payme:{payment_id}"


# Admin payment-history callbacks.  Keep these compact because Telegram limits
# callback_data to 64 bytes.
PAYMENT_HISTORY_PREFIX = "ph:"


def payment_history_page_cb(page: int) -> str:
    return f"ph:l:{page}"


def payment_history_detail_cb(payment_id: int, page: int) -> str:
    return f"ph:d:{payment_id}:{page}"


def payment_history_noop_cb(page: int) -> str:
    return f"ph:n:{page}"


# Payment initiation (shown under each user message inside the group topic).
def pay_init_cb(case_id: int) -> str:
    return f"pay:init:{case_id}"


ADMIN_ENTER_AMOUNT = "admin:enter_amount"


# --- Keyboards -------------------------------------------------------------
def main_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🆕 Yangi murojaat", callback_data=MENU_NEW_CASE)
    builder.button(text="📂 Murojaatlarim", callback_data=MENU_MY_CASES)
    builder.button(text="💳 To'lovlar", callback_data=MENU_PAYMENTS)
    builder.button(text="📞 Bog'lanish", callback_data=MENU_CONTACT)
    builder.button(text="❓ Yordam", callback_data=MENU_HELP)
    builder.adjust(1, 2, 2)
    return builder.as_markup()


def back_to_main() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Orqaga", callback_data=MENU_MAIN)
    return builder.as_markup()


def cases_list(cases) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for case in cases:
        builder.button(text=f"Case #{case.pk} — {case.get_status_display()}", callback_data=case_detail_cb(case.pk))
    builder.button(text="⬅️ Orqaga", callback_data=MENU_MAIN)
    builder.adjust(1)
    return builder.as_markup()


def case_detail(case_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✍️ Xabar qo'shish", callback_data=case_add_message_cb(case_id))
    builder.button(text="ℹ️ Status", callback_data=case_status_cb(case_id))
    builder.button(text="⬅️ Orqaga", callback_data=MENU_MY_CASES)
    builder.adjust(2, 1)
    return builder.as_markup()


def payment_keyboard(payment_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Click orqali to'lash", callback_data=payment_click_cb(payment_id))
    builder.button(text="Payme orqali to'lash", callback_data=payment_payme_cb(payment_id))
    builder.button(text="⬅️ Orqaga", callback_data=MENU_MAIN)
    builder.adjust(1)
    return builder.as_markup()


def topic_payment_button(case_id: int) -> InlineKeyboardMarkup:
    """Button attached to a user's message inside the group topic (staff only)."""
    builder = InlineKeyboardBuilder()
    builder.button(text="💳 To'lovga yo'naltirish", callback_data=pay_init_cb(case_id))
    return builder.as_markup()


def user_payment_request(payme_url: str | None, click_url: str | None) -> InlineKeyboardMarkup | None:
    """Real Payme/Click payment buttons, side by side, in one message.

    Returns None when neither provider is configured (no usable URL).
    """
    if not payme_url and not click_url:
        return None
    builder = InlineKeyboardBuilder()
    if payme_url:
        builder.button(text="🟢 Payme", url=payme_url)
    if click_url:
        builder.button(text="🔵 Click", url=click_url)
    builder.adjust(2)  # side by side
    return builder.as_markup()


def payments_list(items: list[tuple[object, str | None, str | None]]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for payment, payme_url, click_url in items:
        amount = f"{int(payment.amount):,}".replace(",", " ")
        if payme_url:
            builder.button(text=f"🟢 Payme • {amount} so'm", url=payme_url)
        if click_url:
            builder.button(text=f"🔵 Click • {amount} so'm", url=click_url)
    builder.button(text="⬅️ Orqaga", callback_data=MENU_MAIN)
    builder.adjust(1)
    return builder.as_markup()


ADMIN_HOME = "admin:home"
ADMIN_USERS = "admin:users"
ADMIN_PAYMENTS = payment_history_page_cb(0)


def admin_panel() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="💵 To'lov miqdorini kiritish", callback_data=ADMIN_ENTER_AMOUNT)
    builder.button(text="💳 To'lovlar tarixi", callback_data=ADMIN_PAYMENTS)
    builder.button(text="👥 Foydalanuvchilar", callback_data=ADMIN_USERS)
    builder.adjust(1)
    return builder.as_markup()


def admin_payment_history(payments, *, page: int, total_pages: int) -> InlineKeyboardMarkup:
    """Payment rows followed by deterministic pagination controls."""
    rows: list[list[InlineKeyboardButton]] = []
    status_icons = {
        "pending": "⏳",
        "paid": "✅",
        "failed": "❌",
        "cancelled": "🚫",
        "refunded": "↩️",
    }

    for payment in payments:
        amount = f"{int(payment.amount):,}".replace(",", " ")
        customer = " ".join(payment.case.user.display_name.split())
        if len(customer) > 20:
            customer = f"{customer[:19]}…"
        icon = status_icons.get(payment.status, "💳")
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{icon} #{payment.pk} • {amount} {payment.currency} • {customer}",
                    callback_data=payment_history_detail_cb(payment.pk, page),
                )
            ]
        )

    navigation: list[InlineKeyboardButton] = []
    if page > 0:
        navigation.append(
            InlineKeyboardButton(text="⬅️ Oldingi", callback_data=payment_history_page_cb(page - 1))
        )
    navigation.append(
        InlineKeyboardButton(
            text=f"{page + 1}/{total_pages}",
            callback_data=payment_history_noop_cb(page),
        )
    )
    if page + 1 < total_pages:
        navigation.append(
            InlineKeyboardButton(text="Keyingi ➡️", callback_data=payment_history_page_cb(page + 1))
        )
    rows.append(navigation)
    rows.append([InlineKeyboardButton(text="⬅️ Boshqaruv paneli", callback_data=ADMIN_HOME)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_payment_detail(page: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Ro'yxatga qaytish", callback_data=payment_history_page_cb(page))],
            [InlineKeyboardButton(text="🏠 Boshqaruv paneli", callback_data=ADMIN_HOME)],
        ]
    )


def admin_users_list(users) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for u in users:
        flag = "🚫" if u.is_blocked else "👤"
        builder.button(
            text=f"{flag} {u.display_name} • {int(u.balance):,} so'm".replace(",", " "),
            callback_data=f"admin:user:{u.pk}",
        )
    builder.button(text="⬅️ Orqaga", callback_data=ADMIN_HOME)
    builder.adjust(1)
    return builder.as_markup()


def admin_user_detail(user) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if user.is_blocked:
        builder.button(text="✅ Blokdan chiqarish", callback_data=f"admin:user:unblock:{user.pk}")
    else:
        builder.button(text="🚫 Bloklash", callback_data=f"admin:user:block:{user.pk}")
    builder.button(text="➕ Pul qo'shish", callback_data=f"admin:user:addbal:{user.pk}")
    builder.button(text="➖ Pul ayirish", callback_data=f"admin:user:subbal:{user.pk}")
    builder.button(text="⬅️ Orqaga", callback_data=ADMIN_USERS)
    builder.adjust(1, 2, 1)
    return builder.as_markup()
