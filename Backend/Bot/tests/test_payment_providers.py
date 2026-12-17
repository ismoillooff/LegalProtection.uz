import base64
import hashlib
import json
from unittest.mock import patch

from django.test import TestCase, override_settings

from apps.cases.models import CaseStatus
from apps.cases.services import create_case_for_user
from apps.payments import services as payment_services
from apps.payments.models import ClickTransaction, Payment, PaymeTransaction
from apps.payments.providers import click, payme
from apps.users.models import TelegramUser

CLICK_SETTINGS = dict(
    CLICK_SERVICE_ID="111",
    CLICK_MERCHANT_ID="222",
    CLICK_MERCHANT_USER_ID="333",
    CLICK_SECRET_KEY="secret",
)
PAYME_SETTINGS = dict(PAYME_MERCHANT_ID="mid", PAYME_SECRET_KEY="paymekey", PAYME_TEST_MODE=False)


class _Base(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=555, first_name="Ali")
        self.case = create_case_for_user(
            self.user, topic_name="Ali", group_chat_id=-100, message_thread_id=12
        )
        self.payment = Payment.objects.create(case=self.case, amount=100000)


class MarkPaidTests(_Base):
    def test_mark_paid_sets_vip_and_status(self):
        with patch.object(payment_services.notify, "send_message") as send:
            payment_services.mark_paid_and_notify(self.payment, transaction_id="t1")
        self.payment.refresh_from_db()
        self.user.refresh_from_db()
        self.case.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.PAID)
        self.assertTrue(self.user.is_vip)
        self.assertEqual(self.case.status, CaseStatus.IN_PROGRESS)
        # one message to the group, one to the user
        self.assertEqual(send.call_count, 2)

    def test_idempotent(self):
        with patch.object(payment_services.notify, "send_message"):
            payment_services.mark_paid_and_notify(self.payment, transaction_id="t1")
            payment_services.mark_paid_and_notify(self.payment, transaction_id="t1")
        self.assertEqual(Payment.objects.filter(status=Payment.Status.PAID).count(), 1)


@override_settings(**CLICK_SETTINGS)
class ClickTests(_Base):
    def _params(self, action, with_prepare=False, merchant_trans_id=None, click_trans_id="9001"):
        p = {
            "click_trans_id": click_trans_id,
            "click_paydoc_id": "8001",
            "service_id": "111",
            "merchant_trans_id": str(merchant_trans_id or self.payment.pk),
            "amount": "100000",
            "action": action,
            "sign_time": "2026-06-07 10:00:00",
        }
        if with_prepare:
            p["merchant_prepare_id"] = str(self.payment.pk)
        base = [p["click_trans_id"], p["service_id"], "secret", p["merchant_trans_id"]]
        if with_prepare:
            base.append(p["merchant_prepare_id"])
        base += [p["amount"], p["action"], p["sign_time"]]
        p["sign_string"] = hashlib.md5("".join(base).encode()).hexdigest()
        return p

    def test_build_url(self):
        url = click.build_url(self.payment)
        self.assertIn("service_id=111", url)
        self.assertIn("merchant_id=222", url)
        self.assertIn("merchant_user_id=333", url)
        self.assertIn(f"transaction_param={self.payment.pk}", url)

    @override_settings(CLICK_RETURN_URL="https://t.me/LegalsUzBot")
    def test_build_url_omits_telegram_return_url(self):
        # Click's hosted checkout rejects t.me return links ("opens but errors").
        url = click.build_url(self.payment)
        self.assertNotIn("return_url", url)

    @override_settings(CLICK_RETURN_URL="https://legalprotection.uz/paid")
    def test_build_url_keeps_web_return_url(self):
        url = click.build_url(self.payment)
        self.assertIn("return_url=", url)

    def test_prepare_ok(self):
        res = click.handle_prepare(self._params("0"))
        self.assertEqual(res["error"], click.SUCCESS)
        self.assertEqual(res["merchant_prepare_id"], self.payment.pk)
        self.assertTrue(ClickTransaction.objects.filter(click_trans_id="9001").exists())

    def test_prepare_ok_with_telegram_id_attribute(self):
        res = click.handle_prepare(
            self._params("0", merchant_trans_id=self.user.telegram_id, click_trans_id="9002")
        )
        self.assertEqual(res["error"], click.SUCCESS)
        self.assertEqual(res["merchant_prepare_id"], self.payment.pk)
        self.assertTrue(ClickTransaction.objects.filter(click_trans_id="9002", payment=self.payment).exists())

    def test_prepare_prefers_pending_telegram_id_payment_over_legacy_id_collision(self):
        Payment.objects.create(
            id=self.user.telegram_id,
            case=self.case,
            amount=999,
            status=Payment.Status.CANCELLED,
        )

        res = click.handle_prepare(
            self._params("0", merchant_trans_id=self.user.telegram_id, click_trans_id="9004")
        )

        self.assertEqual(res["error"], click.SUCCESS)
        self.assertEqual(res["merchant_prepare_id"], self.payment.pk)
        self.assertTrue(ClickTransaction.objects.filter(click_trans_id="9004", payment=self.payment).exists())

    def test_prepare_view_accepts_no_slash_url(self):
        params = self._params("0", merchant_trans_id=self.user.telegram_id, click_trans_id="9005")
        res = self.client.post("/payments/click/prepare", data=params)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["error"], click.SUCCESS)
        self.assertTrue(ClickTransaction.objects.filter(click_trans_id="9005", payment=self.payment).exists())

    def test_prepare_view_accepts_json_body(self):
        params = self._params("0", merchant_trans_id=self.user.telegram_id, click_trans_id="9006")
        res = self.client.post(
            "/payments/click/prepare/",
            data=json.dumps(params),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["error"], click.SUCCESS)
        self.assertTrue(ClickTransaction.objects.filter(click_trans_id="9006", payment=self.payment).exists())

    def test_bad_sign(self):
        params = self._params("0")
        params["sign_string"] = "deadbeef"
        res = click.handle_prepare(params)
        self.assertEqual(res["error"], click.SIGN_CHECK_FAILED)

    def test_wrong_action(self):
        params = self._params("1")
        res = click.handle_prepare(params)
        self.assertEqual(res["error"], click.ACTION_NOT_FOUND)

    def test_wrong_amount(self):
        params = self._params("0")
        params["amount"] = "999"
        base = [
            params["click_trans_id"], params["service_id"], "secret", params["merchant_trans_id"],
            params["amount"], params["action"], params["sign_time"],
        ]
        params["sign_string"] = hashlib.md5("".join(base).encode()).hexdigest()
        res = click.handle_prepare(params)
        self.assertEqual(res["error"], click.INCORRECT_AMOUNT)

    def test_complete_marks_paid(self):
        params = self._params("1", with_prepare=True)
        params["error"] = "0"
        params["sign_string"] = hashlib.md5(
            "".join([
                params["click_trans_id"], params["service_id"], "secret", params["merchant_trans_id"],
                params["merchant_prepare_id"], params["amount"], params["action"], params["sign_time"],
            ]).encode()
        ).hexdigest()
        with patch.object(payment_services.notify, "send_message"):
            res = click.handle_complete(params)
        self.assertEqual(res["error"], click.SUCCESS)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.PAID)
        tx = ClickTransaction.objects.get(click_trans_id="9001")
        self.assertEqual(tx.state, ClickTransaction.State.COMPLETED)

    def test_complete_marks_paid_with_telegram_id_attribute(self):
        params = self._params(
            "1",
            with_prepare=True,
            merchant_trans_id=self.user.telegram_id,
            click_trans_id="9003",
        )
        params["error"] = "0"
        with patch.object(payment_services.notify, "send_message"):
            res = click.handle_complete(params)
        self.assertEqual(res["error"], click.SUCCESS)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.PAID)
        tx = ClickTransaction.objects.get(click_trans_id="9003")
        self.assertEqual(tx.state, ClickTransaction.State.COMPLETED)

    def test_complete_is_idempotent_for_same_transaction(self):
        params = self._params("1", with_prepare=True)
        params["error"] = "0"
        with patch.object(payment_services.notify, "send_message"):
            first = click.handle_complete(params)
            second = click.handle_complete(params)
        self.assertEqual(first["error"], click.SUCCESS)
        self.assertEqual(second["error"], click.SUCCESS)
        self.assertEqual(ClickTransaction.objects.filter(click_trans_id="9001").count(), 1)

    def test_complete_wrong_prepare_id(self):
        params = self._params("1", with_prepare=True)
        params["merchant_prepare_id"] = str(self.payment.pk + 100)
        params["sign_string"] = hashlib.md5(
            "".join([
                params["click_trans_id"], params["service_id"], "secret", params["merchant_trans_id"],
                params["merchant_prepare_id"], params["amount"], params["action"], params["sign_time"],
            ]).encode()
        ).hexdigest()
        res = click.handle_complete(params)
        self.assertEqual(res["error"], click.TRANSACTION_NOT_FOUND)

    def test_complete_cancelled(self):
        params = self._params("1", with_prepare=True)
        params["error"] = "-5017"
        with patch.object(payment_services.notify, "send_message"):
            res = click.handle_complete(params)
        self.assertEqual(res["error"], click.TRANSACTION_CANCELLED)
        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.CANCELLED)
        tx = ClickTransaction.objects.get(click_trans_id="9001")
        self.assertEqual(tx.state, ClickTransaction.State.CANCELLED)


@override_settings(**PAYME_SETTINGS)
class PaymeTests(_Base):
    def _auth(self, key="paymekey"):
        return "Basic " + base64.b64encode(f"Paycom:{key}".encode()).decode()

    def _body(self, method, params, rpc_id=1):
        return {"method": method, "params": params, "id": rpc_id}

    def test_build_url(self):
        url = payme.build_url(self.payment)
        self.assertTrue(url.startswith("https://checkout.paycom.uz/"))
        decoded = base64.b64decode(url.rsplit("/", 1)[1]).decode()
        self.assertIn("m=mid", decoded)
        self.assertIn(f"ac.telegram_user_id={self.user.telegram_id}", decoded)
        self.assertIn("a=10000000", decoded)  # 100000 so'm * 100

    @override_settings(PAYME_MERCHANT_ID="mid", PAYME_SECRET_KEY="paymekey", PAYME_ACCOUNT_FIELD="user_id")
    def test_build_url_uses_configured_account_field(self):
        url = payme.build_url(self.payment)
        decoded = base64.b64decode(url.rsplit("/", 1)[1]).decode()
        self.assertIn(f"ac.user_id={self.user.telegram_id}", decoded)

    def test_auth_failure(self):
        res = payme.handle(self._body("CheckPerformTransaction", {}), self._auth("wrong"))
        self.assertEqual(res["error"]["code"], payme.ERR_AUTH)

    @override_settings(PAYME_MERCHANT_ID="mid", PAYME_SECRET_KEY="paymekey", PAYME_TEST_KEY="sandboxkey")
    def test_sandbox_test_key_authenticates(self):
        params = {"amount": 999, "account": {"telegram_user_id": self.user.telegram_id}}
        res = payme.handle(self._body("CheckPerformTransaction", params), self._auth("sandboxkey"))
        self.assertEqual(res["error"]["code"], payme.ERR_INVALID_AMOUNT)

    @override_settings(
        PAYME_MERCHANT_ID="mid",
        PAYME_SECRET_KEY="paymekey",
        PAYME_EXTRA_AUTH_KEYS=["fallback1", "fallback2"],
    )
    def test_extra_auth_key_authenticates(self):
        params = {"amount": 999, "account": {"telegram_user_id": self.user.telegram_id}}
        res = payme.handle(self._body("CreateTransaction", {"id": "tx_extra_key", "time": 1, **params}), self._auth("fallback2"))
        self.assertEqual(res["error"]["code"], payme.ERR_INVALID_AMOUNT)

    def test_check_perform_ok(self):
        params = {"amount": 10000000, "account": {"telegram_user_id": self.user.telegram_id}}
        res = payme.handle(self._body("CheckPerformTransaction", params), self._auth())
        self.assertTrue(res["result"]["allow"])

    @override_settings(PAYME_MERCHANT_ID="mid", PAYME_SECRET_KEY="paymekey", PAYME_ACCOUNT_FIELD="user_id")
    def test_check_perform_with_configured_account_field(self):
        params = {"amount": 10000000, "account": {"user_id": self.user.telegram_id}}
        res = payme.handle(self._body("CheckPerformTransaction", params), self._auth())
        self.assertTrue(res["result"]["allow"])

    def test_legacy_payment_id_account_still_works(self):
        params = {"amount": 10000000, "account": {"payment_id": self.payment.pk}}
        res = payme.handle(self._body("CheckPerformTransaction", params), self._auth())
        self.assertTrue(res["result"]["allow"])

    def test_create_and_perform(self):
        account = {"payment_id": self.payment.pk}
        create = payme.handle(
            self._body("CreateTransaction", {"id": "tx1", "time": 1700000000000, "amount": 10000000, "account": account}),
            self._auth(),
        )
        self.assertEqual(create["result"]["state"], PaymeTransaction.STATE_CREATED)
        with patch.object(payment_services.notify, "send_message"):
            perform = payme.handle(self._body("PerformTransaction", {"id": "tx1"}), self._auth())
        self.assertEqual(perform["result"]["state"], PaymeTransaction.STATE_COMPLETED)
        self.payment.refresh_from_db()
        self.user.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.PAID)
        self.assertTrue(self.user.is_vip)

    def test_wrong_amount(self):
        params = {"amount": 999, "account": {"telegram_user_id": self.user.telegram_id}}
        res = payme.handle(self._body("CheckPerformTransaction", params), self._auth())
        self.assertEqual(res["error"]["code"], payme.ERR_INVALID_AMOUNT)

    def test_wrong_amount_with_telegram_user_id_does_not_return_account_error(self):
        params = {"amount": 999, "account": {"telegram_user_id": self.user.telegram_id}}
        res = payme.handle(self._body("CreateTransaction", {"id": "tx_bad_amount", "time": 1, **params}), self._auth())
        self.assertEqual(res["error"]["code"], payme.ERR_INVALID_AMOUNT)

    @override_settings(PAYME_MERCHANT_ID="mid", PAYME_SECRET_KEY="paymekey", PAYME_TEST_MODE=True)
    def test_payme_sandbox_invalid_account_sentinel_returns_account_error(self):
        params = {
            "amount": payme.SANDBOX_INVALID_ACCOUNT_AMOUNT,
            "account": {"telegram_user_id": self.user.telegram_id},
        }
        res = payme.handle(self._body("CheckPerformTransaction", params), self._auth())
        self.assertTrue(-31099 <= res["error"]["code"] <= -31050)
        res = payme.handle(
            self._body("CreateTransaction", {"id": "tx_invalid_account", "time": 1, **params}),
            self._auth(),
        )
        self.assertTrue(-31099 <= res["error"]["code"] <= -31050)

    def test_repeated_create_returns_existing_transaction(self):
        account = {"payment_id": self.payment.pk}
        first = payme.handle(
            self._body("CreateTransaction", {"id": "txA", "time": 1, "amount": 10000000, "account": account}),
            self._auth(),
        )
        second = payme.handle(
            self._body("CreateTransaction", {"id": "txA", "time": 2, "amount": 10000000, "account": account}),
            self._auth(),
        )
        self.assertEqual(second["result"], first["result"])

    def test_create_when_busy_returns_account_error(self):
        account = {"payment_id": self.payment.pk}
        payme.handle(
            self._body("CreateTransaction", {"id": "txA", "time": 1, "amount": 10000000, "account": account}),
            self._auth(),
        )
        # A second, different transaction while the first is active -> account-range error.
        res = payme.handle(
            self._body("CreateTransaction", {"id": "txB", "time": 2, "amount": 10000000, "account": account}),
            self._auth(),
        )
        self.assertEqual(res["error"]["code"], payme.ERR_ORDER_UNAVAILABLE)
        self.assertTrue(-31099 <= res["error"]["code"] <= -31050)

    def test_create_after_timeout_expires_old_transaction(self):
        account = {"payment_id": self.payment.pk}
        payme.handle(
            self._body("CreateTransaction", {"id": "txA", "time": 1, "amount": 10000000, "account": account}),
            self._auth(),
        )
        res = payme.handle(
            self._body(
                "CreateTransaction",
                {"id": "txB", "time": payme.TRANSACTION_TIMEOUT_MS + 2, "amount": 10000000, "account": account},
            ),
            self._auth(),
        )
        self.assertEqual(res["result"]["state"], PaymeTransaction.STATE_CREATED)
        self.assertEqual(PaymeTransaction.objects.get(transaction_id="txA").state, PaymeTransaction.STATE_CANCELLED)

    def test_set_fiscal_data(self):
        account = {"payment_id": self.payment.pk}
        payme.handle(
            self._body("CreateTransaction", {"id": "txFiscal", "time": 1, "amount": 10000000, "account": account}),
            self._auth(),
        )
        res = payme.handle(
            self._body(
                "SetFiscalData",
                {"id": "txFiscal", "type": "PERFORM", "fiscal_data": {"qr_code_url": "https://example.test/qr"}},
            ),
            self._auth(),
        )
        self.assertTrue(res["result"]["success"])
        tx = PaymeTransaction.objects.get(transaction_id="txFiscal")
        self.assertEqual(tx.fiscal_payload["perform_data"]["qr_code_url"], "https://example.test/qr")

    def test_set_fiscal_data_unknown_receipt(self):
        res = payme.handle(
            self._body(
                "SetFiscalData",
                {"id": "missing", "type": "PERFORM", "fiscal_data": {"qr_code_url": "https://example.test/qr"}},
            ),
            self._auth(),
        )
        self.assertEqual(res["error"]["code"], payme.ERR_FISCAL_RECEIPT_NOT_FOUND)

    def test_check_perform_when_paid_returns_account_error(self):
        with patch.object(payment_services.notify, "send_message"):
            payment_services.mark_paid_and_notify(self.payment, transaction_id="x")
        params = {"amount": 10000000, "account": {"payment_id": self.payment.pk}}
        res = payme.handle(self._body("CheckPerformTransaction", params), self._auth())
        self.assertTrue(-31099 <= res["error"]["code"] <= -31050)
