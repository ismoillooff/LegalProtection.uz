from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from asgiref.sync import async_to_sync
from django.test import TestCase, override_settings

from apps.cases.models import Case, CaseStatus
from apps.cases.services import create_case_for_user
from apps.payments.models import Payment
from apps.users.models import TelegramUser
from Bot.handlers import cases as cases_handler
from Bot.handlers import payments
from Bot.handlers import start as start_handler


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
        self.state = None


def fake_group_message(text):
    return SimpleNamespace(text=text, reply=AsyncMock())


class PaymentAmountTests(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=555, first_name="Ali")
        self.case = create_case_for_user(
            self.user, topic_name="Ali", group_chat_id=-100, message_thread_id=12
        )

    def test_amount_creates_payment_and_requests_user(self):
        msg = fake_group_message("100 000")
        state = FakeState({"case_id": self.case.pk})
        with patch.object(payments.routing, "send_payment_request_to_user", new=AsyncMock()) as send:
            async_to_sync(payments.receive_amount)(msg, state)

        payment = Payment.objects.get(case=self.case)
        self.assertEqual(int(payment.amount), 100000)
        self.assertEqual(payment.status, Payment.Status.PENDING)
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, CaseStatus.WAITING_PAYMENT)
        send.assert_awaited_once()
        self.assertTrue(state.cleared)

    def test_invalid_amount_rejected(self):
        msg = fake_group_message("salom")
        state = FakeState({"case_id": self.case.pk})
        async_to_sync(payments.receive_amount)(msg, state)
        self.assertEqual(Payment.objects.count(), 0)
        msg.reply.assert_awaited_once()

@override_settings(TELEGRAM_ADMIN_IDS=[7000454062])
class AdminGuardTests(TestCase):
    def _admin_message(self):
        return SimpleNamespace(
            from_user=SimpleNamespace(id=7000454062, username="a", first_name="A", last_name=None, language_code="uz"),
            chat=SimpleNamespace(id=7000454062, type="private"),
            text=None,
            answer=AsyncMock(),
        )

    def test_admin_start_shows_panel_no_user_created(self):
        msg = self._admin_message()
        state = FakeState()
        async_to_sync(start_handler.handle_start)(msg, state)
        msg.answer.assert_awaited_once()
        self.assertEqual(TelegramUser.objects.filter(telegram_id=7000454062).count(), 0)

    def test_admin_message_not_turned_into_case(self):
        msg = self._admin_message()
        state = FakeState()
        async_to_sync(cases_handler.forward_message)(msg, state)
        msg.answer.assert_awaited_once()
        self.assertEqual(Case.objects.count(), 0)

    def test_admin_test_mode_switches_to_user_flow(self):
        msg = self._admin_message()
        state = FakeState()
        async_to_sync(start_handler.handle_test_mode)(msg, state)

        user = TelegramUser.objects.get(telegram_id=7000454062)
        self.assertFalse(user.private_is_admin)
        self.assertGreaterEqual(msg.answer.await_count, 2)

    def test_admin_mode_switches_back_to_panel(self):
        user = TelegramUser.objects.create(telegram_id=7000454062, private_is_admin=False)
        msg = self._admin_message()
        state = FakeState()
        async_to_sync(start_handler.handle_admin_mode)(msg, state)

        user.refresh_from_db()
        self.assertTrue(user.private_is_admin)
        self.assertGreaterEqual(msg.answer.await_count, 2)


@override_settings(TELEGRAM_ADMIN_IDS=[7000454062])
class PaymentGateTests(TestCase):
    """A user with a case awaiting payment can't chat until they pay: their
    message is deleted and the payment links are re-sent."""

    def setUp(self):
        self.user = TelegramUser.objects.create(
            telegram_id=555, first_name="Ali", phone_number="+998900000000"
        )
        self.case = create_case_for_user(
            self.user, topic_name="Ali", group_chat_id=-100, message_thread_id=12
        )

    def _user_message(self, text="yana bir savol"):
        return SimpleNamespace(
            from_user=SimpleNamespace(
                id=555, is_bot=False, username="u", first_name="Ali",
                last_name=None, language_code="uz",
            ),
            chat=SimpleNamespace(id=555, type="private"),
            text=text, caption=None, photo=None, document=None,
            voice=None, video=None, audio=None,
            message_id=99, message_thread_id=None,
            model_dump=lambda **kw: {"message_id": 99, "text": text},
            delete=AsyncMock(), answer=AsyncMock(),
        )

    def test_waiting_payment_deletes_message_and_resends_links(self):
        Payment.objects.create(
            case=self.case, amount=100000, status=Payment.Status.PENDING
        )
        self.case.status = CaseStatus.WAITING_PAYMENT
        self.case.save(update_fields=["status"])
        msg = self._user_message()
        with patch.object(cases_handler.routing, "send_payment_request_to_user", new=AsyncMock()) as send, \
             patch.object(cases_handler.routing, "send_user_message_to_topic", new=AsyncMock()) as fwd:
            async_to_sync(cases_handler.forward_message)(msg, FakeState())
        msg.delete.assert_awaited_once()
        send.assert_awaited_once()
        fwd.assert_not_awaited()  # not forwarded to the lawyers' group

    def test_waiting_payment_without_pending_payment_still_forwards(self):
        # Defensive: status waiting but no pending Payment -> don't trap the user.
        self.case.status = CaseStatus.WAITING_PAYMENT
        self.case.save(update_fields=["status"])
        msg = self._user_message()
        with patch.object(cases_handler.routing, "send_payment_request_to_user", new=AsyncMock()) as send, \
             patch.object(cases_handler.routing, "send_user_message_to_topic", new=AsyncMock()) as fwd:
            async_to_sync(cases_handler.forward_message)(msg, FakeState())
        send.assert_not_awaited()
        msg.delete.assert_not_awaited()
        fwd.assert_awaited_once()

    def test_get_pending_payment_eager_loads_case_and_user(self):
        # Regression: re-sending links runs in an async context, so the payment
        # must arrive with case+user preloaded (payme.build_url reads
        # payment.case.user.telegram_id) or Django raises SynchronousOnlyOperation.
        from apps.payments import services as payment_services

        Payment.objects.create(
            case=self.case, amount=100000, status=Payment.Status.PENDING
        )
        fetched = payment_services.get_pending_payment(self.case)
        with self.assertNumQueries(0):
            _ = fetched.case.user.telegram_id

    def test_active_case_message_is_forwarded_normally(self):
        msg = self._user_message()
        with patch.object(cases_handler.routing, "send_payment_request_to_user", new=AsyncMock()) as send, \
             patch.object(cases_handler.routing, "send_user_message_to_topic", new=AsyncMock()) as fwd:
            async_to_sync(cases_handler.forward_message)(msg, FakeState())
        send.assert_not_awaited()
        msg.delete.assert_not_awaited()
        fwd.assert_awaited_once()
