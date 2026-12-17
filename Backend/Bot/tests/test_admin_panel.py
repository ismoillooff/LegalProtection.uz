from types import SimpleNamespace
from unittest.mock import AsyncMock

from asgiref.sync import async_to_sync
from django.test import TestCase

from apps.users.models import TelegramUser
from Bot.handlers import admin_panel


class FakeState:
    def __init__(self, data=None):
        self._data = data or {}
        self.cleared = False
        self.state = None

    async def get_data(self):
        return self._data

    async def update_data(self, **kwargs):
        self._data.update(kwargs)

    async def set_state(self, state):
        self.state = state

    async def clear(self):
        self.cleared = True


def fake_message(text):
    return SimpleNamespace(text=text, answer=AsyncMock())


def fake_callback(data, user_id=7000454062):
    return SimpleNamespace(
        data=data,
        from_user=SimpleNamespace(id=user_id),
        message=SimpleNamespace(answer=AsyncMock(), edit_text=AsyncMock()),
        answer=AsyncMock(),
    )


class AmountConfirmTests(TestCase):
    def test_amount_confirmed_with_value(self):
        msg = fake_message("2000")
        state = FakeState()
        async_to_sync(admin_panel.receive_amount)(msg, state)
        msg.answer.assert_awaited_once()
        sent_text = msg.answer.await_args.args[0]
        self.assertIn("2 000", sent_text)
        self.assertTrue(state.cleared)

    def test_invalid_amount(self):
        msg = fake_message("xxx")
        state = FakeState()
        async_to_sync(admin_panel.receive_amount)(msg, state)
        self.assertFalse(state.cleared)


class BalanceTests(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=321, first_name="Ali", balance=0)

    def test_add_balance(self):
        msg = fake_message("50 000")
        state = FakeState({"user_pk": self.user.pk})
        async_to_sync(admin_panel.receive_balance_add)(msg, state)
        self.user.refresh_from_db()
        self.assertEqual(int(self.user.balance), 50000)

    def test_subtract_balance(self):
        self.user.balance = 70000
        self.user.save()
        msg = fake_message("20000")
        state = FakeState({"user_pk": self.user.pk})
        async_to_sync(admin_panel.receive_balance_sub)(msg, state)
        self.user.refresh_from_db()
        self.assertEqual(int(self.user.balance), 50000)


class BlockTests(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=999, first_name="Vali")

    def test_block_and_unblock(self):
        state = FakeState()
        cb = fake_callback(f"admin:user:block:{self.user.pk}")
        async_to_sync(admin_panel.user_action)(cb, state)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_blocked)

        cb2 = fake_callback(f"admin:user:unblock:{self.user.pk}")
        async_to_sync(admin_panel.user_action)(cb2, state)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_blocked)

    def test_user_detail_shown(self):
        state = FakeState()
        cb = fake_callback(f"admin:user:{self.user.pk}")
        async_to_sync(admin_panel.user_action)(cb, state)
        cb.message.edit_text.assert_awaited_once()
