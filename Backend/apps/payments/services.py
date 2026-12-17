"""Payment business logic.

Click/Payme provider webhooks call this service layer after provider-specific
signature, amount, and transaction-state checks pass.
"""
from __future__ import annotations

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.cases.models import Case, CaseStatus
from apps.cases.services import set_case_status

from . import notify
from .models import CashFlowEntry, Payment


def create_pending_payment(
    case: Case,
    amount: Decimal | int | str,
    provider: str = Payment.Provider.MANUAL,
    currency: str = "UZS",
) -> Payment:
    return Payment.objects.create(
        case=case,
        provider=provider,
        amount=Decimal(str(amount)),
        currency=currency,
        status=Payment.Status.PENDING,
    )


def get_pending_payment(case: Case) -> Payment | None:
    """Latest still-unpaid payment for a case, used to re-send its links.

    ``case`` and ``case.user`` are eager-loaded so callers can build payment
    links (which read ``payment.case.user.telegram_id``) from an async context
    without triggering a synchronous ORM query.
    """
    return (
        case.payments.filter(status=Payment.Status.PENDING)
        .select_related("case", "case__user")
        .order_by("-created_at")
        .first()
    )


def mark_payment_paid(payment: Payment, payload: dict | None = None, transaction_id: str | None = None) -> Payment:
    payment.status = Payment.Status.PAID
    payment.paid_at = timezone.now()
    if payload is not None:
        payment.payload = payload
    if transaction_id:
        payment.provider_transaction_id = transaction_id
    payment.save(update_fields=["status", "paid_at", "payload", "provider_transaction_id"])
    return payment


def mark_payment_failed(payment: Payment, payload: dict | None = None) -> Payment:
    payment.status = Payment.Status.FAILED
    if payload is not None:
        payment.payload = payload
    payment.save(update_fields=["status", "payload"])
    return payment


def sync_payment_income(payment: Payment) -> CashFlowEntry:
    """Create or refresh the one authoritative income row for a paid payment."""

    occurred_at = payment.paid_at or timezone.now()
    entry, _ = CashFlowEntry.objects.update_or_create(
        payment=payment,
        kind=CashFlowEntry.Kind.PAYMENT,
        is_automatic=True,
        defaults={
            "direction": CashFlowEntry.Direction.INCOME,
            "amount": payment.amount,
            "currency": payment.currency.upper(),
            "description": f"Payment #{payment.pk} — {payment.get_provider_display()}",
            "details": {
                "provider": payment.provider,
                "provider_transaction_id": payment.provider_transaction_id,
            },
            "occurred_at": occurred_at,
            "created_by": None,
        },
    )
    return entry


def sync_payment_refund(payment: Payment) -> CashFlowEntry:
    """Create or refresh the one authoritative expense row for a refund."""

    occurred_at = payment.cancelled_at or timezone.now()
    entry, _ = CashFlowEntry.objects.update_or_create(
        payment=payment,
        kind=CashFlowEntry.Kind.REFUND,
        is_automatic=True,
        defaults={
            "direction": CashFlowEntry.Direction.EXPENSE,
            "amount": payment.amount,
            "currency": payment.currency.upper(),
            "description": f"Payment #{payment.pk} qaytarildi",
            "details": {
                "provider": payment.provider,
                "provider_transaction_id": payment.provider_transaction_id,
            },
            "occurred_at": occurred_at,
            "created_by": None,
        },
    )
    return entry


def _format_amount(amount) -> str:
    return f"{int(amount):,}".replace(",", " ")


def _send_paid_notifications(payment: Payment, sender) -> None:
    case = payment.case
    user = case.user
    amount = _format_amount(payment.amount)
    provider = payment.get_provider_display()
    sender(
        case.group_chat_id,
        (
            "✅ <b>Foydalanuvchi to'lovni amalga oshirdi va VIP deb belgilandi.</b>\n"
            f"Miqdor: <b>{amount} so'm</b>\n"
            f"To'lov tizimi: {provider}"
        ),
        message_thread_id=case.message_thread_id,
    )
    sender(
        user.telegram_id,
        "✅ To'lovingiz qabul qilindi. Rahmat! Endi suhbatni davom ettirishingiz mumkin.",
    )


def mark_paid_and_notify(
    payment: Payment,
    payload: dict | None = None,
    transaction_id: str | None = None,
    *,
    async_notify: bool = False,
) -> Payment:
    """Confirm a payment: mark paid, flag the client VIP, and notify the topic.

    Idempotent — calling it again for an already-paid payment is a no-op.
    Called from the (synchronous) Click/Payme webhook views.
    """
    newly_paid = False
    with transaction.atomic():
        locked = (
            Payment.objects.select_for_update()
            .select_related("case", "case__user")
            .get(pk=payment.pk)
        )
        if locked.status != Payment.Status.PAID:
            mark_payment_paid(locked, payload=payload, transaction_id=transaction_id)
            case = locked.case
            user = case.user
            if not user.is_vip:
                user.is_vip = True
                user.save(update_fields=["is_vip", "updated_at"])

            # Paid -> the consultation can continue.
            set_case_status(case, CaseStatus.IN_PROGRESS)
            newly_paid = True

        # Also repairs a missing ledger row when a legacy paid payment is
        # replayed by its provider.
        sync_payment_income(locked)

    if not newly_paid:
        return locked

    if async_notify:
        transaction.on_commit(lambda: _send_paid_notifications(locked, notify.send_message_async))
    else:
        _send_paid_notifications(locked, notify.send_message)
    return locked


def cancel_payment(payment: Payment, payload: dict | None = None) -> Payment:
    """Cancel a pending payment or refund one which had already been paid.

    Provider cancellation retries are idempotent.  A paid/refunded payment has
    exactly one matching automatic refund expense in the cashflow ledger.
    """

    with transaction.atomic():
        locked = Payment.objects.select_for_update().get(pk=payment.pk)
        was_paid = (
            locked.status in (Payment.Status.PAID, Payment.Status.REFUNDED)
            or locked.paid_at is not None
        )
        locked.status = Payment.Status.REFUNDED if was_paid else Payment.Status.CANCELLED
        if locked.cancelled_at is None:
            locked.cancelled_at = timezone.now()
        if payload is not None:
            locked.payload = payload
        locked.save(update_fields=["status", "cancelled_at", "payload"])
        if was_paid:
            # Keep the original income for a complete audit trail, and record
            # the reversing outflow separately.
            sync_payment_income(locked)
            sync_payment_refund(locked)
    return locked
