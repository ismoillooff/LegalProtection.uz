"""Click (my.click.uz) SHOP-API integration: payment link + Prepare/Complete."""
from __future__ import annotations

import hashlib
import json
import logging
import time
import urllib.request
from datetime import timedelta
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.payments import services
from apps.payments.models import ClickTransaction, Payment

logger = logging.getLogger("bot.payments.click")

# Click result codes.
SUCCESS = 0
SIGN_CHECK_FAILED = -1
INCORRECT_AMOUNT = -2
ACTION_NOT_FOUND = -3
ALREADY_PAID = -4
ORDER_NOT_FOUND = -5
TRANSACTION_NOT_FOUND = -6
REQUEST_ERROR = -8
TRANSACTION_CANCELLED = -9

ACTION_PREPARE = "0"
ACTION_COMPLETE = "1"


def build_url(payment: Payment) -> str | None:
    """Return the my.click.uz checkout URL, or None if Click isn't configured."""
    if not (settings.CLICK_SERVICE_ID and settings.CLICK_MERCHANT_ID):
        return None

    params = {
        "service_id": settings.CLICK_SERVICE_ID,
        "merchant_id": settings.CLICK_MERCHANT_ID,
        "amount": _format_amount(payment.amount),
        # Click sends transaction_param back as merchant_trans_id. Use our
        # Payment id so repeated same-amount requests from one Telegram user
        # cannot be matched to the wrong pending payment.
        "transaction_param": payment.pk,
    }
    if settings.CLICK_MERCHANT_USER_ID:
        params["merchant_user_id"] = settings.CLICK_MERCHANT_USER_ID
    # NOTE: we intentionally do NOT pass return_url. Click's hosted checkout
    # validates the return address against the merchant's allowed domains and
    # cannot redirect into the Telegram app, so a t.me deep link makes the page
    # error out ("link opens but errors"). It is also redundant: the bot already
    # messages the user on success via services.mark_paid_and_notify().
    return_url = getattr(settings, "CLICK_RETURN_URL", "")
    if return_url and return_url.startswith(("http://", "https://")) and "t.me/" not in return_url:
        params["return_url"] = return_url

    query = urlencode(params)
    return f"https://my.click.uz/services/pay?{query}"


def _format_amount(amount: Decimal) -> str:
    amount = Decimal(str(amount))
    if amount == amount.to_integral_value():
        return str(int(amount))
    return format(amount.normalize(), "f")


def _sign(params: dict, *, complete: bool) -> str:
    parts = [
        str(params.get("click_trans_id", "")),
        str(params.get("service_id", "")),
        settings.CLICK_SECRET_KEY,
        str(params.get("merchant_trans_id", "")),
    ]
    if complete:
        parts.append(str(params.get("merchant_prepare_id", "")))
    parts += [
        str(params.get("amount", "")),
        str(params.get("action", "")),
        str(params.get("sign_time", "")),
    ]
    return hashlib.md5("".join(parts).encode("utf-8")).hexdigest()


def _is_valid_request(params: dict, *, complete: bool) -> bool:
    if not (settings.CLICK_SERVICE_ID and settings.CLICK_SECRET_KEY):
        logger.warning("Click callback received while Click settings are incomplete")
        return False
    if str(params.get("service_id", "")) != str(settings.CLICK_SERVICE_ID):
        return False
    return _sign(params, complete=complete) == str(params.get("sign_string", ""))


def _get_payment_by_id(raw_id: object) -> Payment | None:
    try:
        return Payment.objects.select_related("case", "case__user").get(pk=int(raw_id))
    except (Payment.DoesNotExist, ValueError, TypeError):
        return None


def _get_payment_by_telegram_id(params: dict) -> Payment | None:
    try:
        telegram_id = int(params.get("merchant_trans_id"))
        amount = _decimal_amount(params)
    except (InvalidOperation, ValueError, TypeError):
        return None
    return (
        Payment.objects.select_related("case", "case__user")
        .filter(
            case__user__telegram_id=telegram_id,
            amount=amount,
            status=Payment.Status.PENDING,
        )
        .order_by("-created_at")
        .first()
    )


def _merchant_trans_matches(payment: Payment, merchant_trans_id: object) -> bool:
    raw_id = str(merchant_trans_id or "")
    return raw_id in {str(payment.pk), str(payment.case.user.telegram_id)}


def _get_payment_for_prepare(params: dict) -> Payment | None:
    click_trans_id = str(params.get("click_trans_id", ""))
    if click_trans_id:
        try:
            return (
                ClickTransaction.objects.select_related("payment", "payment__case", "payment__case__user")
                .get(click_trans_id=click_trans_id)
                .payment
            )
        except ClickTransaction.DoesNotExist:
            pass

    return _get_payment_by_telegram_id(params) or _get_payment_by_id(params.get("merchant_trans_id"))


def _get_payment_for_complete(params: dict) -> Payment | None:
    payment = _get_payment_by_id(params.get("merchant_prepare_id"))
    if payment and _merchant_trans_matches(payment, params.get("merchant_trans_id")):
        return payment
    return _get_payment_by_telegram_id(params) or _get_payment_by_id(params.get("merchant_trans_id"))


def _amount_matches(params: dict, payment: Payment) -> bool:
    try:
        requested = Decimal(str(params.get("amount", "0"))).quantize(Decimal("0.01"))
        expected = Decimal(str(payment.amount)).quantize(Decimal("0.01"))
        return requested == expected
    except (InvalidOperation, ValueError):
        return False


def _decimal_amount(params: dict) -> Decimal:
    return Decimal(str(params.get("amount", "0"))).quantize(Decimal("0.01"))


def _click_error(params: dict) -> int:
    try:
        return int(params.get("error", "0"))
    except (TypeError, ValueError):
        return 0


def _log_result(stage: str, params: dict, payment: Payment | None, error: int, note: str) -> None:
    """Record every callback outcome so failures are diagnosable from the logs.

    Click hides the merchant's error code behind a generic "no response" message
    on its checkout page, so without this we can't tell sign-failures from
    order-not-found in production. We log identifiers and the hashed sign_string
    (never the secret key, which Click does not send).
    """
    level = logging.INFO if error == SUCCESS else logging.WARNING
    logger.log(
        level,
        "click %s: error=%s (%s) click_trans_id=%s merchant_trans_id=%s "
        "merchant_prepare_id=%s amount=%s action=%s payment=%s",
        stage,
        error,
        note,
        params.get("click_trans_id"),
        params.get("merchant_trans_id"),
        params.get("merchant_prepare_id"),
        params.get("amount"),
        params.get("action"),
        payment.pk if payment else None,
    )


def _prepare_response(params: dict, payment: Payment | None, *, error: int, note: str) -> dict:
    _log_result("prepare", params, payment, error, note)
    return {
        "click_trans_id": params.get("click_trans_id"),
        "merchant_trans_id": params.get("merchant_trans_id"),
        "merchant_prepare_id": payment.pk if payment else None,
        "error": error,
        "error_note": note,
    }


def _complete_response(params: dict, payment: Payment | None, *, error: int, note: str) -> dict:
    _log_result("complete", params, payment, error, note)
    return {
        "click_trans_id": params.get("click_trans_id"),
        "merchant_trans_id": params.get("merchant_trans_id"),
        "merchant_confirm_id": payment.pk if payment else None,
        "error": error,
        "error_note": note,
    }


def handle_prepare(params: dict) -> dict:
    if str(params.get("action", "")) != ACTION_PREPARE:
        return _prepare_response(params, None, error=ACTION_NOT_FOUND, note="Action not found")
    if not _is_valid_request(params, complete=False):
        return _prepare_response(params, None, error=SIGN_CHECK_FAILED, note="Invalid sign")

    payment = _get_payment_for_prepare(params)
    if payment is None:
        return _prepare_response(params, None, error=ORDER_NOT_FOUND, note="Order not found")
    if payment.status == Payment.Status.PAID:
        return _prepare_response(params, payment, error=ALREADY_PAID, note="Already paid")
    if not _amount_matches(params, payment):
        return _prepare_response(params, payment, error=INCORRECT_AMOUNT, note="Incorrect amount")

    with transaction.atomic():
        locked_payment = Payment.objects.select_for_update().get(pk=payment.pk)
        tx, created = ClickTransaction.objects.get_or_create(
            click_trans_id=str(params.get("click_trans_id")),
            defaults={
                "payment": locked_payment,
                "merchant_prepare_id": locked_payment.pk,
                "amount": _decimal_amount(params),
                "sign_time": str(params.get("sign_time", "")),
                "raw_payload": dict(params),
            },
        )
        if not created and tx.payment_id != locked_payment.pk:
            return _prepare_response(params, locked_payment, error=REQUEST_ERROR, note="Transaction belongs to another order")
        if tx.state == ClickTransaction.State.CANCELLED:
            return _prepare_response(params, locked_payment, error=TRANSACTION_CANCELLED, note="Transaction cancelled")
        if locked_payment.status == Payment.Status.PAID or tx.state == ClickTransaction.State.COMPLETED:
            return _prepare_response(params, locked_payment, error=ALREADY_PAID, note="Already paid")
        if not created:
            tx.error = SUCCESS
            tx.error_note = "Success"
            tx.sign_time = str(params.get("sign_time", ""))
            tx.raw_payload = dict(params)
            tx.save(update_fields=["error", "error_note", "sign_time", "raw_payload"])

    return _prepare_response(params, payment, error=SUCCESS, note="Success")


def handle_complete(params: dict) -> dict:
    if str(params.get("action", "")) != ACTION_COMPLETE:
        return _complete_response(params, None, error=ACTION_NOT_FOUND, note="Action not found")
    if not _is_valid_request(params, complete=True):
        return _complete_response(params, None, error=SIGN_CHECK_FAILED, note="Invalid sign")

    payment = _get_payment_for_complete(params)
    if payment is None:
        return _complete_response(params, None, error=ORDER_NOT_FOUND, note="Order not found")
    if not _amount_matches(params, payment):
        return _complete_response(params, payment, error=INCORRECT_AMOUNT, note="Incorrect amount")
    if not _merchant_trans_matches(payment, params.get("merchant_trans_id")):
        return _complete_response(params, payment, error=TRANSACTION_NOT_FOUND, note="Transaction not found")
    if str(params.get("merchant_prepare_id", "")) != str(payment.pk):
        return _complete_response(params, payment, error=TRANSACTION_NOT_FOUND, note="Transaction not found")

    click_trans_id = str(params.get("click_trans_id"))
    with transaction.atomic():
        locked_payment = Payment.objects.select_for_update().select_related("case", "case__user").get(pk=payment.pk)
        tx, _ = ClickTransaction.objects.select_for_update().get_or_create(
            click_trans_id=click_trans_id,
            defaults={
                "payment": locked_payment,
                "merchant_prepare_id": locked_payment.pk,
                "amount": _decimal_amount(params),
                "sign_time": str(params.get("sign_time", "")),
                "raw_payload": dict(params),
            },
        )
        if tx.payment_id != locked_payment.pk:
            return _complete_response(params, locked_payment, error=REQUEST_ERROR, note="Transaction belongs to another order")
        if tx.state == ClickTransaction.State.COMPLETED:
            return _complete_response(params, locked_payment, error=SUCCESS, note="Success")

        click_error = _click_error(params)
        if click_error < 0:
            if locked_payment.status == Payment.Status.PAID:
                return _complete_response(params, locked_payment, error=ALREADY_PAID, note="Already paid")
            tx.state = ClickTransaction.State.CANCELLED
            tx.error = TRANSACTION_CANCELLED
            tx.error_note = str(params.get("error_note", "Transaction cancelled"))
            tx.raw_payload = dict(params)
            tx.cancelled_at = timezone.now()
            tx.save(update_fields=["state", "error", "error_note", "raw_payload", "cancelled_at"])
            if locked_payment.status == Payment.Status.PENDING:
                services.cancel_payment(locked_payment, payload=dict(params))
            return _complete_response(params, locked_payment, error=TRANSACTION_CANCELLED, note="Transaction cancelled")

        if locked_payment.status == Payment.Status.PAID:
            return _complete_response(params, locked_payment, error=ALREADY_PAID, note="Already paid")

        locked_payment.provider = Payment.Provider.CLICK
        locked_payment.save(update_fields=["provider"])
        services.mark_paid_and_notify(
            locked_payment,
            payload=dict(params),
            transaction_id=click_trans_id,
            async_notify=True,
        )
        tx.state = ClickTransaction.State.COMPLETED
        tx.click_paydoc_id = str(params.get("click_paydoc_id", ""))
        tx.error = SUCCESS
        tx.error_note = "Success"
        tx.sign_time = str(params.get("sign_time", ""))
        tx.raw_payload = dict(params)
        tx.completed_at = timezone.now()
        tx.save(
            update_fields=[
                "state",
                "click_paydoc_id",
                "error",
                "error_note",
                "sign_time",
                "raw_payload",
                "completed_at",
            ]
        )

    return _complete_response(params, payment, error=SUCCESS, note="Success")


# --- Merchant API reconciliation -------------------------------------------
#
# Click's inbound Prepare/Complete callbacks do not reliably reach this server
# (Click's outbound firewall + the Cloudflare hop), so paid orders can get
# stuck PENDING. The outbound direction is reliable: api.click.uz answers from
# here. We poll payment status for pending orders and credit anything Click
# already debited. Runs from the reconcile_click_payments management command.

MERCHANT_API_BASE = "https://api.click.uz/v2/merchant"
# payment_status value Click returns for a successfully settled payment.
PAYMENT_STATUS_PAID = 2
_CLICK_TZ = ZoneInfo("Asia/Tashkent")


def _merchant_api_headers() -> dict:
    ts = str(int(time.time()))
    digest = hashlib.sha1((ts + settings.CLICK_SECRET_KEY).encode("utf-8")).hexdigest()
    return {
        "Auth": f"{settings.CLICK_MERCHANT_USER_ID}:{digest}:{ts}",
        "Accept": "application/json",
    }


def fetch_status_by_mti(merchant_trans_id: int | str, payment_date: str) -> dict | None:
    """Ask Click for the status of a payment by our merchant_trans_id.

    ``payment_date`` is the Tashkent-local YYYY-MM-DD date the payment was made
    on the Click side. Returns the decoded JSON or None on network failure.
    """
    if not (settings.CLICK_SERVICE_ID and settings.CLICK_SECRET_KEY and settings.CLICK_MERCHANT_USER_ID):
        return None
    url = (
        f"{MERCHANT_API_BASE}/payment/status_by_mti/"
        f"{settings.CLICK_SERVICE_ID}/{merchant_trans_id}/{payment_date}"
    )
    req = urllib.request.Request(url, headers=_merchant_api_headers())
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        logger.exception("click status_by_mti failed for mti=%s date=%s", merchant_trans_id, payment_date)
        return None


def _candidate_dates(payment: Payment) -> list[str]:
    start = payment.created_at.astimezone(_CLICK_TZ).date()
    end = timezone.now().astimezone(_CLICK_TZ).date()
    days = (end - start).days
    return [(start + timedelta(days=i)).isoformat() for i in range(days + 1)]


def _credit_from_status(payment: Payment, data: dict) -> bool:
    """Mark a pending payment paid from a positive status_by_mti answer."""
    paydoc_id = str(data.get("payment_id", "") or "")
    with transaction.atomic():
        locked = (
            Payment.objects.select_for_update()
            .select_related("case", "case__user")
            .get(pk=payment.pk)
        )
        if locked.status != Payment.Status.PENDING:
            return False
        tx = locked.click_transactions.order_by("-created_at").first()
        if tx is None:
            tx = ClickTransaction(
                payment=locked,
                click_trans_id=f"reconciled-{paydoc_id or locked.pk}",
                merchant_prepare_id=locked.pk,
                amount=locked.amount,
            )
        tx.state = ClickTransaction.State.COMPLETED
        tx.click_paydoc_id = paydoc_id
        tx.error = SUCCESS
        tx.error_note = "Reconciled via status_by_mti"
        tx.raw_payload = {"source": "status_by_mti", **data}
        tx.completed_at = timezone.now()
        tx.save()

        locked.provider = Payment.Provider.CLICK
        locked.save(update_fields=["provider"])
        services.mark_paid_and_notify(
            locked,
            payload={"source": "click_status_by_mti", **data},
            transaction_id=paydoc_id or tx.click_trans_id,
        )
    logger.info(
        "click reconcile: payment=%s credited (paydoc_id=%s status=%s)",
        locked.pk,
        paydoc_id,
        data.get("payment_status"),
    )
    return True


def reconcile_pending_payments(max_age_days: int = 3) -> list[int]:
    """Credit pending payments Click reports as paid; returns credited ids."""
    since = timezone.now() - timedelta(days=max_age_days)
    credited: list[int] = []
    pending = Payment.objects.select_related("case", "case__user").filter(
        status=Payment.Status.PENDING, created_at__gte=since
    )
    for payment in pending:
        for payment_date in _candidate_dates(payment):
            data = fetch_status_by_mti(payment.pk, payment_date)
            if not data or data.get("error_code") != 0:
                continue
            status = data.get("payment_status")
            if status == PAYMENT_STATUS_PAID:
                if _credit_from_status(payment, data):
                    credited.append(payment.pk)
                break
            # A failed attempt on this date doesn't rule out a successful
            # retry on a later date — keep scanning.
            logger.info(
                "click reconcile: payment=%s date=%s status=%s (%s) — not paid",
                payment.pk,
                payment_date,
                status,
                data.get("error_note"),
            )
    return credited
