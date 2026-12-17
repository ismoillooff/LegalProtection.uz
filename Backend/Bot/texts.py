"""User-facing bot strings (Uzbek), centralized for easy editing."""

WELCOME = (
    "Assalomu alaykum! 👋\n"
    "Advokatlik byurosi botiga xush kelibsiz.\n\n"
    "Davom etish uchun telefon raqamingizni yuboring."
)

ASK_PHONE_CONTACT = "Iltimos, pastdagi tugma orqali telefon raqamingizni yuboring."
ASK_PHONE_MANUAL = (
    "Iltimos, telefon raqamingizni <b>+998XXXXXXXXX</b> ko'rinishida yozing."
)
PHONE_INVALID = "Telefon raqam noto'g'ri formatda. Iltimos, <b>+998XXXXXXXXX</b> ko'rinishida yuboring."
PHONE_NOT_OWN = "Iltimos, o'zingizning telefon raqamingizni yuboring."
PHONE_SAVED = "Rahmat! Telefon raqamingiz saqlandi. ✅"

CHAT_READY = (
    "Savolingizni shu yerga yozing — matn, rasm, hujjat yoki ovozli xabar yuborishingiz mumkin.\n"
    "Advokatlarimiz tez orada javob beradi."
)

MAIN_MENU = "Asosiy menyu. Kerakli bo'limni tanlang:"

NEW_CASE_PROMPT = (
    "Huquqiy muammoingizni batafsil yozing.\n"
    "Matn, rasm, hujjat yoki voice yuborishingiz mumkin."
)
CASE_CREATED = (
    "Murojaatingiz qabul qilindi. ✅\n"
    "Advokatlarimiz tez orada javob beradi. Qo'shimcha xabarlaringizni shu yerga yozishingiz mumkin."
)
MESSAGE_ADDED_TO_CASE = "Xabaringiz murojaatingizga qo'shildi. ✅"
NO_ACTIVE_CASE = (
    "Sizda ochiq murojaat yo'q.\n"
    "Yangi murojaat boshlash uchun \"🆕 Yangi murojaat\" tugmasini bosing."
)

MY_CASES_EMPTY = "Sizda hali murojaatlar yo'q."
MY_CASES_TITLE = "Sizning murojaatlaringiz:"
PAYMENTS_PLACEHOLDER = "To'lovlar bo'limi tez orada ishga tushadi."
PAYMENTS_TITLE = "💳 To'lovlar bo'limi. To'lash uchun xizmatni tanlang:"
PAYMENTS_EMPTY = "Sizda hozircha kutilayotgan to'lov yo'q."
CONTACT_INFO = (
    "📞 Bog'lanish:\n"
    "Telefon: +998 71 000 00 00\n"
    "Ish vaqti: Dush–Shan, 09:00–18:00"
)
HELP_TEXT = (
    "❓ Yordam:\n"
    "• \"Yangi murojaat\" — huquqiy muammoingizni yuborasiz.\n"
    "• \"Murojaatlarim\" — oldingi murojaatlaringiz.\n"
    "• Advokat javobi shu bot orqali sizga yetkaziladi."
)

GENERIC_ERROR = "Kechirasiz, texnik xatolik yuz berdi. Iltimos, birozdan so'ng qayta urinib ko'ring."
CASE_CLOSED_NOTICE = "Murojaatingiz yopildi. Rahmat!"

# --- Admin / payments ------------------------------------------------------
ADMIN_PANEL = "🛠 <b>Boshqaruv paneli</b>\n\nQuyidagi tugmalar orqali boshqaruvni amalga oshiring."
ADMIN_TEST_MODE_ENABLED = "Test rejimi yoqildi. Endi bot sizni oddiy user sifatida ko'radi."
ADMIN_MODE_ENABLED = "Admin rejimi yoqildi."
ADMIN_ONLY = "Bu buyruq faqat adminlar uchun."
PAYMENT_ASK_AMOUNT = "💵 To'lov miqdorini kiriting (so'mda).\nMasalan: <code>100000</code>"
PAYMENT_AMOUNT_INVALID = "Iltimos, to'g'ri miqdor kiriting. Masalan: <code>100000</code>"
PAYMENT_REQUEST_SENT = "✅ To'lov so'rovi mijozga yuborildi: {amount} so'm."
PAYMENT_PROVIDER_SELECTED = "Tanlandi: {provider}. To'lov tizimi tez orada ulanadi. ⏳"
ADMIN_AMOUNT_SAVED = "✅ To'lov miqdori kiritildi: <b>{amount} so'm</b>."
ADMIN_PAYMENTS_EMPTY = "💳 <b>To'lovlar tarixi</b>\n\nHozircha to'lovlar mavjud emas."
ADMIN_PAYMENT_NOT_FOUND = "To'lov topilmadi yoki o'chirilgan."
ADMIN_PAYMENT_PAGE_NOT_FOUND = "So'ralgan sahifa mavjud emas."
ADMIN_PAYMENT_CALLBACK_INVALID = "Noto'g'ri so'rov. Ro'yxatni qayta oching."

# User management
ADMIN_USERS_TITLE = "👥 <b>Foydalanuvchilar</b>\nBoshqarish uchun foydalanuvchini tanlang:"
ADMIN_USERS_EMPTY = "Hozircha foydalanuvchilar yo'q."
ADMIN_USER_NOT_FOUND = "Foydalanuvchi topilmadi."
ADMIN_ASK_ADD_AMOUNT = "➕ Qancha pul qo'shamiz? (so'mda)\nMasalan: <code>50000</code>"
ADMIN_ASK_SUB_AMOUNT = "➖ Qancha pul ayiramiz? (so'mda)\nMasalan: <code>50000</code>"
USER_BLOCKED_NOTICE = "Siz bloklangansiz. Iltimos, administrator bilan bog'laning."


def admin_user_card(user) -> str:
    balance = f"{int(user.balance):,}".replace(",", " ")
    username = f"@{user.username}" if user.username else "—"
    return (
        "👤 <b>Foydalanuvchi</b>\n"
        f"Ism: {user.display_name}\n"
        f"Username: {username}\n"
        f"Telefon: {user.phone_number or '—'}\n"
        f"Telegram ID: <code>{user.telegram_id}</code>\n"
        f"Balans: <b>{balance} so'm</b>\n"
        f"VIP: {'⭐ ha' if user.is_vip else 'yoq'}\n"
        f"Holati: {'🚫 Bloklangan' if user.is_blocked else '✅ Aktiv'}"
    )


def payment_request_text(amount: str) -> str:
    return (
        "💳 <b>To'lov</b>\n\n"
        f"Hurmatli mijoz, suhbatni davom ettirish uchun to'lov miqdori: <b>{amount} so'm</b>.\n"
        "Quyidagi to'lov tizimlaridan birini tanlang:"
    )
