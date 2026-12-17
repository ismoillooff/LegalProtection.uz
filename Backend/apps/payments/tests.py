import base64
from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase, override_settings

from apps.cases.services import create_case_for_user
from apps.users.models import TelegramUser

from . import services
from .models import CashFlowEntry, Payment, PaymeTransaction
from .providers import payme


class CashFlowServiceTests(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=441122, first_name="Ledger")
        self.case = create_case_for_user(
            self.user,
            topic_name="Ledger case",
            group_chat_id=-100,
            message_thread_id=12,
        )
        self.payment = Payment.objects.create(case=self.case, amount="100000.00")

    def test_paid_payment_creates_one_idempotent_income_entry(self):
        with patch.object(services.notify, "send_message"):
            services.mark_paid_and_notify(self.payment, transaction_id="provider-1")
            services.mark_paid_and_notify(self.payment, transaction_id="provider-1")

        rows = CashFlowEntry.objects.filter(
            payment=self.payment,
            kind=CashFlowEntry.Kind.PAYMENT,
            is_automatic=True,
        )
        self.assertEqual(rows.count(), 1)
        entry = rows.get()
        self.assertEqual(entry.direction, CashFlowEntry.Direction.INCOME)
        self.assertEqual(entry.amount, Decimal("100000.00"))

    def test_cancelling_paid_payment_records_one_refund_expense(self):
        with patch.object(services.notify, "send_message"):
            services.mark_paid_and_notify(self.payment)
        services.cancel_payment(self.payment, payload={"reason": "refund"})
        services.cancel_payment(self.payment, payload={"reason": "retry"})

        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.REFUNDED)
        refunds = CashFlowEntry.objects.filter(
            payment=self.payment,
            kind=CashFlowEntry.Kind.REFUND,
            is_automatic=True,
        )
        self.assertEqual(refunds.count(), 1)
        self.assertEqual(refunds.get().direction, CashFlowEntry.Direction.EXPENSE)

    def test_cancelling_pending_payment_does_not_create_refund(self):
        services.cancel_payment(self.payment)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.CANCELLED)
        self.assertFalse(CashFlowEntry.objects.filter(payment=self.payment).exists())


@override_settings(
    PAYME_MERCHANT_ID="merchant",
    PAYME_SECRET_KEY="secret",
    PAYME_TEST_MODE=False,
    PAYME_ACCOUNT_FIELD="telegram_user_id",
)
class PaymePaymentBindingTests(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=778899, first_name="Payme")
        self.case = create_case_for_user(
            self.user,
            topic_name="Payme case",
            group_chat_id=-100,
            message_thread_id=13,
        )
        self.payment = Payment.objects.create(case=self.case, amount="99000.00")

    def test_new_link_binds_configured_account_to_payment_id(self):
        url = payme.build_url(self.payment)
        decoded = base64.b64decode(url.rsplit("/", 1)[1]).decode()
        self.assertIn(f"ac.payment_id={self.payment.pk}", decoded)
        self.assertIn(f"ac.telegram_user_id={self.user.telegram_id}", decoded)

    def test_legacy_telegram_user_callback_remains_supported(self):
        payment = payme._find_payment(
            {
                "amount": 9_900_000,
                "account": {"telegram_user_id": self.user.telegram_id},
            }
        )
        self.assertEqual(payment.pk, self.payment.pk)

    def test_perform_rolls_back_transaction_and_payment_together(self):
        transaction = PaymeTransaction.objects.create(
            payment=self.payment,
            transaction_id="atomic-1",
            amount=9_900_000,
            state=PaymeTransaction.STATE_CREATED,
            create_time=1,
        )
        with patch.object(services, "sync_payment_income", side_effect=RuntimeError("ledger failed")):
            with self.assertRaises(RuntimeError):
                payme.perform_transaction({"id": transaction.transaction_id})

        transaction.refresh_from_db()
        self.payment.refresh_from_db()
        self.assertEqual(transaction.state, PaymeTransaction.STATE_CREATED)
        self.assertEqual(self.payment.status, Payment.Status.PENDING)

    def test_repeated_perform_repairs_legacy_completed_transaction(self):
        transaction = PaymeTransaction.objects.create(
            payment=self.payment,
            transaction_id="legacy-inconsistent",
            amount=9_900_000,
            state=PaymeTransaction.STATE_COMPLETED,
            create_time=1,
            perform_time=2,
        )
        with patch.object(services.notify, "send_message"):
            result = payme.perform_transaction({"id": transaction.transaction_id})

        self.payment.refresh_from_db()
        self.assertEqual(result["state"], PaymeTransaction.STATE_COMPLETED)
        self.assertEqual(self.payment.status, Payment.Status.PAID)
        self.assertTrue(
            CashFlowEntry.objects.filter(
                payment=self.payment,
                kind=CashFlowEntry.Kind.PAYMENT,
            ).exists()
        )
