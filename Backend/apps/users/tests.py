from django.test import TestCase

from apps.users import services
from apps.users.models import TelegramUser
from apps.users.services import TelegramIdentity


class NormalizePhoneTests(TestCase):
    def test_valid_full_format(self):
        self.assertEqual(services.normalize_phone("+998901234567"), "+998901234567")

    def test_adds_plus_for_998_prefix(self):
        self.assertEqual(services.normalize_phone("998901234567"), "+998901234567")

    def test_national_part_only(self):
        self.assertEqual(services.normalize_phone("901234567"), "+998901234567")

    def test_strips_spaces_and_dashes(self):
        self.assertEqual(services.normalize_phone("+998 90 123-45-67"), "+998901234567")

    def test_invalid_returns_none(self):
        self.assertIsNone(services.normalize_phone("12345"))
        self.assertIsNone(services.normalize_phone("hello"))
        self.assertIsNone(services.normalize_phone(""))


class UserServiceTests(TestCase):
    def test_creates_user(self):
        identity = TelegramIdentity(telegram_id=42, username="ali", first_name="Ali")
        user, created = services.get_or_create_user_from_telegram(identity)
        self.assertTrue(created)
        self.assertEqual(user.telegram_id, 42)
        self.assertEqual(TelegramUser.objects.count(), 1)

    def test_updates_existing_user(self):
        TelegramUser.objects.create(telegram_id=42, username="old")
        identity = TelegramIdentity(telegram_id=42, username="new", first_name="Ali")
        user, created = services.get_or_create_user_from_telegram(identity)
        self.assertFalse(created)
        self.assertEqual(user.username, "new")
        self.assertEqual(user.first_name, "Ali")

    def test_update_phone(self):
        user = TelegramUser.objects.create(telegram_id=42)
        services.update_phone_number(user, "+998901234567", verified=True)
        user.refresh_from_db()
        self.assertEqual(user.phone_number, "+998901234567")
        self.assertTrue(user.is_phone_verified)

    def test_display_name_fallbacks(self):
        self.assertEqual(TelegramUser(telegram_id=1, first_name="Ali", last_name="Valiyev").display_name, "Ali Valiyev")
        self.assertEqual(TelegramUser(telegram_id=1, username="ali").display_name, "@ali")
        self.assertEqual(TelegramUser(telegram_id=999).display_name, "User 999")
