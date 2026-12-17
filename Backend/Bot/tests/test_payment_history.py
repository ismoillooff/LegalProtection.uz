from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from asgiref.sync import async_to_sync
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.cases.models import Case, CaseStatus
from apps.payments.models import Payment
from apps.users.models import TelegramUser
from Bot import texts
from Bot.handlers import cases, payment_history, register_handlers
from Bot.keyboards import inline


ADMIN_ID = 7000454062


class FakeState:
    def __init__(self):
        self.cleared = False

    async def clear(self):
        self.cleared = True


def fake_message(user_id: int = ADMIN_ID):
    return SimpleNamespace(
        from_user=SimpleNamespace(id=user_id),
        chat=SimpleNamespace(id=user_id, type="private"),
        answer=AsyncMock(),
    )


def fake_callback(data: str, user_id: int = ADMIN_ID):
    return SimpleNamespace(
        data=data,
        from_user=SimpleNamespace(id=user_id),
        message=SimpleNamespace(
            chat=SimpleNamespace(id=user_id, type="private"),
            edit_text=AsyncMock(),
        ),
        answer=AsyncMock(),
    )


def callback_buttons(markup, prefix: str):
    return [
        button
        for row in markup.inline_keyboard
        for button in row
        if button.callback_data and button.callback_data.startswith(prefix)
    ]


@override_settings(TELEGRAM_ADMIN_IDS=[ADMIN_ID])
class PaymentHistoryTests(TestCase):
    def setUp(self):
        self.customer = TelegramUser.objects.create(
            telegram_id=555,
            first_name="Ali",
            last_name="Valiyev",
            phone_number="+998901234567",
        )
        self.case = Case.objects.create(
            user=self.customer,
            status=CaseStatus.IN_PROGRESS,
            topic_name="Ali Valiyev",
            group_chat_id=-100123,
            message_thread_id=77,
        )

    def create_payments(self, count: int) -> list[Payment]:
        return [
            Payment.objects.create(
                case=self.case,
                amount=100_000 + index,
                currency="UZS",
                status=Payment.Status.PENDING,
                provider=Payment.Provider.MANUAL,
            )
            for index in range(count)
        ]

    def test_command_shows_exactly_twenty_newest_payments(self):
        payments = self.create_payments(25)
        message = fake_message()
        state = FakeState()

        async_to_sync(payment_history.payment_command)(message, state)

        message.answer.assert_awaited_once()
        markup = message.answer.await_args.kwargs["reply_markup"]
        detail_buttons = callback_buttons(markup, "ph:d:")
        self.assertEqual(len(detail_buttons), 20)
        shown_ids = [int(button.callback_data.split(":")[2]) for button in detail_buttons]
        self.assertEqual(shown_ids, [payment.pk for payment in reversed(payments)][0:20])
        self.assertIn("1/2", message.answer.await_args.args[0])
        self.assertTrue(state.cleared)

        callbacks = {button.callback_data for row in markup.inline_keyboard for button in row}
        self.assertIn("ph:l:1", callbacks)
        self.assertNotIn("ph:l:-1", callbacks)
        self.assertIn(inline.ADMIN_HOME, callbacks)

    def test_next_and_previous_navigation(self):
        self.create_payments(25)
        callback = fake_callback("ph:l:1")

        async_to_sync(payment_history.payment_history_callback)(callback, FakeState())

        callback.message.edit_text.assert_awaited_once()
        text = callback.message.edit_text.await_args.args[0]
        markup = callback.message.edit_text.await_args.kwargs["reply_markup"]
        self.assertIn("2/2", text)
        self.assertEqual(len(callback_buttons(markup, "ph:d:")), 5)
        callbacks = {button.callback_data for row in markup.inline_keyboard for button in row}
        self.assertIn("ph:l:0", callbacks)
        self.assertNotIn("ph:l:2", callbacks)
        callback.answer.assert_awaited_once()

    def test_detail_contains_payment_customer_case_and_timestamps(self):
        payment = Payment.objects.create(
            case=self.case,
            amount=250_000,
            currency="UZS",
            status=Payment.Status.PAID,
            provider=Payment.Provider.CLICK,
            provider_transaction_id="click-transaction-42",
            paid_at=timezone.now(),
        )
        callback = fake_callback(f"ph:d:{payment.pk}:0")

        async_to_sync(payment_history.payment_history_callback)(callback, FakeState())

        callback.message.edit_text.assert_awaited_once()
        text = callback.message.edit_text.await_args.args[0]
        self.assertIn(f"To'lov #{payment.pk}", text)
        self.assertIn("250 000 UZS", text)
        self.assertIn("paid", text)
        self.assertIn("click", text)
        self.assertIn("click-transaction-42", text)
        self.assertIn("Ali Valiyev", text)
        self.assertIn(str(self.customer.telegram_id), text)
        self.assertIn(self.customer.phone_number, text)
        self.assertIn(f"Case ID: <code>{self.case.pk}</code>", text)
        self.assertIn("Yaratilgan:", text)
        self.assertIn("To'langan:", text)
        markup = callback.message.edit_text.await_args.kwargs["reply_markup"]
        self.assertEqual(markup.inline_keyboard[0][0].callback_data, "ph:l:0")
        callback.answer.assert_awaited_once()

    def test_deleted_payment_returns_to_list_and_answers_alert(self):
        payment = self.create_payments(1)[0]
        payment_id = payment.pk
        payment.delete()
        callback = fake_callback(f"ph:d:{payment_id}:0")

        async_to_sync(payment_history.payment_history_callback)(callback, FakeState())

        callback.message.edit_text.assert_awaited_once()
        self.assertIn("Hozircha", callback.message.edit_text.await_args.args[0])
        callback.answer.assert_awaited_once_with(
            texts.ADMIN_PAYMENT_NOT_FOUND,
            show_alert=True,
        )

    def test_out_of_range_page_is_clamped_and_answered(self):
        self.create_payments(21)
        callback = fake_callback("ph:l:999")

        async_to_sync(payment_history.payment_history_callback)(callback, FakeState())

        self.assertIn("2/2", callback.message.edit_text.await_args.args[0])
        callback.answer.assert_awaited_once_with(
            texts.ADMIN_PAYMENT_PAGE_NOT_FOUND,
            show_alert=False,
        )

    def test_non_admin_command_is_denied(self):
        message = fake_message(user_id=123456)
        state = FakeState()

        async_to_sync(payment_history.payment_command)(message, state)

        message.answer.assert_awaited_once_with(texts.ADMIN_ONLY)
        self.assertFalse(state.cleared)

    def test_non_admin_callback_is_denied_and_answered(self):
        callback = fake_callback("ph:l:0", user_id=123456)

        async_to_sync(payment_history.payment_history_callback)(callback, FakeState())

        callback.message.edit_text.assert_not_awaited()
        callback.answer.assert_awaited_once_with(texts.ADMIN_ONLY, show_alert=True)


class RouterOrderTests(TestCase):
    def test_payment_command_router_is_before_private_catch_all(self):
        dispatcher = SimpleNamespace(
            update=SimpleNamespace(outer_middleware=Mock()),
            include_router=Mock(),
        )

        register_handlers(dispatcher)

        routers = [call.args[0] for call in dispatcher.include_router.call_args_list]
        self.assertLess(routers.index(payment_history.router), routers.index(cases.router))
