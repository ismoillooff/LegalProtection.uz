"""Payme (Paycom) Merchant API: payment link + JSON-RPC endpoint.

Implements the standard merchant protocol: CheckPerformTransaction,
CreateTransaction, PerformTransaction, CancelTransaction, CheckTransaction,
GetStatement, SetFiscalData. Amounts are handled in tiyin (1 so'm = 100 tiyin).

Docs: https://developer.help.paycom.uz/protokol-merchant-api/
"""
from __future__ import annotations

import base64
import logging
import time
from decimal import Decimal
from urllib.parse import quote, urlencode

from django.conf import settings
from django.db import transaction

from apps.payments import services
from apps.payments.models import Payment, PaymeTransaction

logger = logging.getLogger("bot.payments.payme")

# The legacy account field configured in existing Payme merchant cabinets.
# New links additionally carry payment_id, which is always preferred by the
# callback resolver and binds the checkout to one immutable Payment row.
ACCOUNT_FIELD = "telegram_user_id"
PAYMENT_ACCOUNT_FIELD = "payment_id"

# JSON-RPC / Payme error codes.
ERR_AUTH = -32504
ERR_METHOD_NOT_FOUND = -32601
ERR_PARSE = -32700
ERR_INVALID_PARAMS = -32602
ERR_INVALID_AMOUNT = -31001
ERR_TRANSACTION_NOT_FOUND = -31003
ERR_CANT_PERFORM = -31008
ERR_ACCOUNT_NOT_FOUND = -31050
ERR_FISCAL_RECEIPT_NOT_FOUND = -32001


ERR_ORDER_UNAVAILABLE = -31099

# Payme cancels unperformed transactions after 12 hours.
TRANSACTION_TIMEOUT_MS = 43_200_000
SANDBOX_INVALID_ACCOUNT_AMOUNT = 123_123_123_123


def _msg(text: str) -> dict:
    return {"ru": text, "uz": text, "en": text}


class PaymeError(Exception):
    def __init__(self, code: int, message: str, data: str | None = None):
        super().__init__(message)
        self.code = code
        self.message = _msg(message)
        self.data = data


def build_url(payment: Payment) -> str | None:
    """Return the Payme payment URL, or None if Payme isn't configured.

    When PAYME_FALLBACK_ID is set we return the payme.uz *fallback* link, which
    opens the Payme mobile app directly (the way Click's my.click.uz link does).
    The checkout.paycom.uz link only renders the web checkout and never hands
    off to the app.
    """
    if not settings.PAYME_MERCHANT_ID:
        return None
    amount_tiyin = int(Decimal(str(payment.amount)) * 100)
    fallback_id = getattr(settings, "PAYME_FALLBACK_ID", "")
    account = {PAYMENT_ACCOUNT_FIELD: payment.pk}
    if _account_field() != PAYMENT_ACCOUNT_FIELD:
        account[_account_field()] = payment.case.user.telegram_id
    if fallback_id:
        params = urlencode({**account, "amount": amount_tiyin})
        return f"https://payme.uz/fallback/merchant/?id={fallback_id}&{params}"

    raw_parts = [
        f"m={settings.PAYME_MERCHANT_ID}",
        *(f"ac.{key}={value}" for key, value in account.items()),
        f"a={amount_tiyin}",
        "l=uz",
        "cr=uzs",
    ]
    return_url = getattr(settings, "PAYME_RETURN_URL", "")
    if return_url:
        raw_parts.append(f"c={quote(return_url, safe='')}")
        raw_parts.append("ct=15000")
    raw = ";".join(raw_parts)
    encoded = base64.b64encode(raw.encode("utf-8")).decode("utf-8")
    base = "https://checkout.test.paycom.uz" if settings.PAYME_TEST_MODE else "https://checkout.paycom.uz"
    return f"{base}/{encoded}"


def check_auth(auth_header: str | None) -> bool:
    if not auth_header or not auth_header.startswith("Basic "):
        return False
    try:
        decoded = base64.b64decode(auth_header[6:]).decode("utf-8")
    except Exception:
        return False
    _, _, key = decoded.partition(":")
    allowed_keys = [
        settings.PAYME_SECRET_KEY,
        getattr(settings, "PAYME_TEST_KEY", ""),
        *getattr(settings, "PAYME_EXTRA_AUTH_KEYS", []),
    ]
    return key in {item for item in allowed_keys if item}


# --- helpers ---------------------------------------------------------------
def _account_field() -> str:
    return getattr(settings, "PAYME_ACCOUNT_FIELD", ACCOUNT_FIELD) or ACCOUNT_FIELD


def _find_payment(params: dict) -> Payment:
    account = params.get("account") or {}
    account_field = _account_field()

    # New checkout links always contain this immutable identifier, regardless
    # of the legacy field name configured in the Payme cabinet.
    raw_payment_id = account.get(PAYMENT_ACCOUNT_FIELD)
    if raw_payment_id is not None:
        try:
            return Payment.objects.select_related("case", "case__user").get(pk=int(raw_payment_id))
        except (Payment.DoesNotExist, ValueError, TypeError):
            raise PaymeError(ERR_ACCOUNT_NOT_FOUND, "Order not found", PAYMENT_ACCOUNT_FIELD)

    raw_account = account.get(account_field)
    if raw_account is not None:
        try:
            account_id = int(raw_account)
        except (ValueError, TypeError):
            raise PaymeError(ERR_ACCOUNT_NOT_FOUND, "Order not found", account_field)

        # Some transitional clients placed the Payment id directly in the
        # configured field. Matching the amount also distinguishes a legacy
        # Telegram id that collides with an unrelated Payment primary key.
        exact = (
            Payment.objects.select_related("case", "case__user")
            .filter(pk=account_id)
            .first()
        )
        try:
            requested_amount = int(params.get("amount", 0))
        except (TypeError, ValueError):
            requested_amount = 0
        if exact is not None and int(exact.amount * 100) == requested_amount:
            return exact

        # Backward compatibility for checkout links generated before payment-id
        # binding.  Amount is part of the lookup so multiple pending amounts for
        # one Telegram user cannot be confused.
        legacy_queryset = Payment.objects.select_related("case", "case__user").filter(
            case__user__telegram_id=account_id
        )
        legacy = (
            legacy_queryset.filter(
                amount=Decimal(requested_amount) / 100,
                status=Payment.Status.PENDING,
            )
            .order_by("-created_at")
            .first()
            or legacy_queryset.filter(status=Payment.Status.PENDING)
            .order_by("-created_at")
            .first()
            or legacy_queryset.order_by("-created_at").first()
        )
        if legacy is not None:
            return legacy
        if exact is not None:
            return exact
        raise PaymeError(ERR_ACCOUNT_NOT_FOUND, "Order not found", account_field)

    raise PaymeError(ERR_ACCOUNT_NOT_FOUND, "Order not found", account_field)
def _check_amount(params: dict, payment: Payment) -> None:
    account_field = _account_field()
    # Payme sandbox sends the merchant's real account together with this
    # sentinel amount for its "invalid account parameters" scenario.
    if settings.PAYME_TEST_MODE and int(params.get("amount", 0)) == SANDBOX_INVALID_ACCOUNT_AMOUNT:
        raise PaymeError(ERR_ACCOUNT_NOT_FOUND, "Order not found", account_field)
    if int(params.get("amount", 0)) != int(payment.amount * 100):
        raise PaymeError(ERR_INVALID_AMOUNT, "Incorrect amount")


def _get_transaction(params: dict, *, for_update: bool = False) -> PaymeTransaction:
    try:
        queryset = PaymeTransaction.objects.select_related(
            "payment", "payment__case", "payment__case__user"
        )
        if for_update:
            queryset = queryset.select_for_update()
        return queryset.get(
            transaction_id=params.get("id")
        )
    except PaymeTransaction.DoesNotExist:
        raise PaymeError(ERR_TRANSACTION_NOT_FOUND, "Transaction not found")


def _now_ms() -> int:
    return int(time.time() * 1000)


def _request_time(params: dict) -> int:
    try:
        return int(params.get("time") or _now_ms())
    except (TypeError, ValueError):
        return _now_ms()


def _expire_if_timed_out(tr: PaymeTransaction, now_ms: int) -> bool:
    """Cancel an unperformed Payme transaction after the official 12h timeout."""
    if tr.state != PaymeTransaction.STATE_CREATED:
        return False
    if tr.create_time and now_ms - tr.create_time <= TRANSACTION_TIMEOUT_MS:
        return False
    tr.state = PaymeTransaction.STATE_CANCELLED
    tr.cancel_time = now_ms
    tr.reason = 4  # Payme: timeout cancellation.
    tr.save(update_fields=["state", "cancel_time", "reason"])
    return True


# --- methods ---------------------------------------------------------------
def check_perform_transaction(params: dict) -> dict:
    payment = _find_payment(params)
    _check_amount(params, payment)
    if payment.status == Payment.Status.PAID:
        raise PaymeError(ERR_ORDER_UNAVAILABLE, "Order already paid", _account_field())
    return {"allow": True}


def create_transaction(params: dict) -> dict:
    payment = _find_payment(params)
    _check_amount(params, payment)

    now_ms = _request_time(params)
    existing = PaymeTransaction.objects.filter(transaction_id=params.get("id")).first()
    if existing:
        return {
            "create_time": existing.create_time,
            "transaction": str(existing.pk),
            "state": existing.state,
        }

    if payment.status == Payment.Status.PAID:
        raise PaymeError(ERR_ORDER_UNAVAILABLE, "Order already paid", _account_field())

    active = PaymeTransaction.objects.filter(
        payment=payment, state=PaymeTransaction.STATE_CREATED
    ).first()
    if active is not None and not _expire_if_timed_out(active, now_ms):
        raise PaymeError(ERR_ORDER_UNAVAILABLE, "Order is busy or already paid", _account_field())

    tr = PaymeTransaction.objects.create(
        payment=payment,
        transaction_id=params["id"],
        amount=int(params["amount"]),
        state=PaymeTransaction.STATE_CREATED,
        create_time=now_ms,
    )
    return {"create_time": tr.create_time, "transaction": str(tr.pk), "state": tr.state}


def perform_transaction(params: dict) -> dict:
    with transaction.atomic():
        tr = _get_transaction(params, for_update=True)
        payment = (
            Payment.objects.select_for_update()
            .select_related("case", "case__user")
            .get(pk=tr.payment_id)
        )
        if tr.state == PaymeTransaction.STATE_CREATED:
            if payment.status not in (Payment.Status.PENDING, Payment.Status.FAILED):
                raise PaymeError(ERR_CANT_PERFORM, "Order is not available")
            tr.state = PaymeTransaction.STATE_COMPLETED
            tr.perform_time = _now_ms()
            tr.save(update_fields=["state", "perform_time"])
            payment.provider = Payment.Provider.PAYME
            payment.save(update_fields=["provider"])
            services.mark_paid_and_notify(
                payment,
                payload={"payme_id": tr.transaction_id},
                transaction_id=tr.transaction_id,
            )
            return {"transaction": str(tr.pk), "perform_time": tr.perform_time, "state": tr.state}
        if tr.state == PaymeTransaction.STATE_COMPLETED:
            # Repair rows left inconsistent by deployments that used to commit
            # the Payme state before committing the Payment update.
            if payment.status in (
                Payment.Status.PENDING,
                Payment.Status.FAILED,
                Payment.Status.PAID,
            ):
                payment.provider = Payment.Provider.PAYME
                payment.save(update_fields=["provider"])
                services.mark_paid_and_notify(
                    payment,
                    payload={"payme_id": tr.transaction_id},
                    transaction_id=tr.transaction_id,
                )
            return {"transaction": str(tr.pk), "perform_time": tr.perform_time, "state": tr.state}
        raise PaymeError(ERR_CANT_PERFORM, "Transaction is not active")


def cancel_transaction(params: dict) -> dict:
    with transaction.atomic():
        tr = _get_transaction(params, for_update=True)
        payment = Payment.objects.select_for_update().get(pk=tr.payment_id)
        if tr.state == PaymeTransaction.STATE_CREATED:
            tr.state = PaymeTransaction.STATE_CANCELLED
        elif tr.state == PaymeTransaction.STATE_COMPLETED:
            tr.state = PaymeTransaction.STATE_CANCELLED_AFTER_COMPLETE
        if not tr.cancel_time:
            tr.cancel_time = _now_ms()
        tr.reason = params.get("reason")
        tr.save(update_fields=["state", "cancel_time", "reason"])
        services.cancel_payment(
            payment,
            payload={"payme_id": tr.transaction_id, "reason": tr.reason},
        )
        return {"transaction": str(tr.pk), "cancel_time": tr.cancel_time, "state": tr.state}


def check_transaction(params: dict) -> dict:
    tr = _get_transaction(params)
    return {
        "create_time": tr.create_time,
        "perform_time": tr.perform_time,
        "cancel_time": tr.cancel_time,
        "transaction": str(tr.pk),
        "state": tr.state,
        "reason": tr.reason,
    }


def get_statement(params: dict) -> dict:
    start, end = params.get("from", 0), params.get("to", 0)
    rows = PaymeTransaction.objects.filter(create_time__gte=start, create_time__lte=end)
    account_field = _account_field()
    return {
        "transactions": [
            {
                "id": tr.transaction_id,
                "time": tr.create_time,
                "amount": tr.amount,
                "account": {
                    PAYMENT_ACCOUNT_FIELD: tr.payment_id,
                    **(
                        {account_field: tr.payment.case.user.telegram_id}
                        if account_field != PAYMENT_ACCOUNT_FIELD
                        else {}
                    ),
                },
                "create_time": tr.create_time,
                "perform_time": tr.perform_time,
                "cancel_time": tr.cancel_time,
                "transaction": str(tr.pk),
                "state": tr.state,
                "reason": tr.reason,
            }
            for tr in rows
        ]
    }


def set_fiscal_data(params: dict) -> dict:
    transaction_id = params.get("id")
    fiscal_type = params.get("type")
    fiscal_data = params.get("fiscal_data")

    if not transaction_id:
        raise PaymeError(ERR_INVALID_PARAMS, "Invalid id")
    if fiscal_type not in {"PERFORM", "CANCEL"}:
        raise PaymeError(ERR_INVALID_PARAMS, "Invalid type")
    if not isinstance(fiscal_data, dict):
        raise PaymeError(ERR_INVALID_PARAMS, "Invalid fiscal_data")

    try:
        tr = PaymeTransaction.objects.get(transaction_id=transaction_id)
    except PaymeTransaction.DoesNotExist:
        raise PaymeError(ERR_FISCAL_RECEIPT_NOT_FOUND, "Fiscal receipt not found")

    payload = tr.fiscal_payload or {}
    payload["perform_data" if fiscal_type == "PERFORM" else "cancel_data"] = fiscal_data
    tr.fiscal_payload = payload
    tr.save(update_fields=["fiscal_payload"])
    return {"success": True}


_METHODS = {
    "CheckPerformTransaction": check_perform_transaction,
    "CreateTransaction": create_transaction,
    "PerformTransaction": perform_transaction,
    "CancelTransaction": cancel_transaction,
    "CheckTransaction": check_transaction,
    "GetStatement": get_statement,
    "SetFiscalData": set_fiscal_data,
}


def handle(body: dict, auth_header: str | None) -> dict:
    """Dispatch a Payme JSON-RPC request and return the JSON-RPC response dict."""
    rpc_id = body.get("id")
    if not check_auth(auth_header):
        return {"error": {"code": ERR_AUTH, "message": _msg("Insufficient privileges")}, "id": rpc_id}

    method = _METHODS.get(body.get("method"))
    if method is None:
        return {"error": {"code": ERR_METHOD_NOT_FOUND, "message": _msg("Method not found")}, "id": rpc_id}

    try:
        return {"result": method(body.get("params") or {}), "id": rpc_id}
    except PaymeError as exc:
        error = {"code": exc.code, "message": exc.message}
        if exc.data is not None:
            error["data"] = exc.data
        return {"error": error, "id": rpc_id}
    except Exception:
        logger.exception("Payme handler crashed for method %s", body.get("method"))
        return {"error": {"code": ERR_CANT_PERFORM, "message": _msg("Internal error")}, "id": rpc_id}
