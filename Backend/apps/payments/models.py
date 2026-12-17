from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.cases.models import Case


class Payment(models.Model):
    class Provider(models.TextChoices):
        CLICK = "click", "Click"
        PAYME = "payme", "Payme"
        MANUAL = "manual", "Manual"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"
        REFUNDED = "refunded", "Refunded"

    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="payments")
    provider = models.CharField(max_length=10, choices=Provider.choices, default=Provider.MANUAL)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=8, default="UZS")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    provider_transaction_id = models.CharField(max_length=255, null=True, blank=True)
    payload = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Payment"
        verbose_name_plural = "Payments"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"Payment #{self.pk} — {self.amount} {self.currency} ({self.get_status_display()})"


class PaymeTransaction(models.Model):
    """Payme Merchant API transaction state machine (TZ payments)."""

    # Payme transaction states.
    STATE_CREATED = 1
    STATE_COMPLETED = 2
    STATE_CANCELLED = -1
    STATE_CANCELLED_AFTER_COMPLETE = -2

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name="payme_transactions")
    transaction_id = models.CharField(max_length=64, unique=True, db_index=True)
    amount = models.BigIntegerField(help_text="Amount in tiyin")
    state = models.IntegerField(default=STATE_CREATED)
    reason = models.IntegerField(null=True, blank=True)
    create_time = models.BigIntegerField(default=0)
    perform_time = models.BigIntegerField(default=0)
    cancel_time = models.BigIntegerField(default=0)
    fiscal_payload = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Payme transaction"
        verbose_name_plural = "Payme transactions"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"Payme {self.transaction_id} (state={self.state})"


class ClickTransaction(models.Model):
    class State(models.TextChoices):
        PREPARED = "prepared", "Prepared"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name="click_transactions")
    click_trans_id = models.CharField(max_length=64, unique=True, db_index=True)
    click_paydoc_id = models.CharField(max_length=64, null=True, blank=True)
    merchant_prepare_id = models.BigIntegerField(db_index=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    state = models.CharField(max_length=16, choices=State.choices, default=State.PREPARED)
    error = models.IntegerField(default=0)
    error_note = models.CharField(max_length=255, blank=True, default="")
    sign_time = models.CharField(max_length=64, blank=True, default="")
    raw_payload = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Click transaction"
        verbose_name_plural = "Click transactions"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"Click {self.click_trans_id} ({self.state})"


class CashFlowEntry(models.Model):
    """Immutable automatic or staff-managed financial ledger entry.

    Automatic payment/refund entries are tied to a Payment and uniquely keyed
    by ``(payment, kind)``.  This makes provider retries idempotent while still
    allowing independent manual income, expenses, and adjustments.
    """

    class Direction(models.TextChoices):
        INCOME = "income", "Kirim"
        EXPENSE = "expense", "Chiqim"

    class Kind(models.TextChoices):
        PAYMENT = "payment", "To‘lov"
        REFUND = "refund", "Qaytarish"
        MANUAL = "manual", "Qo‘lda"
        ADJUSTMENT = "adjustment", "Tuzatish"

    direction = models.CharField(max_length=10, choices=Direction.choices)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    currency = models.CharField(
        max_length=8,
        default="UZS",
        validators=[
            RegexValidator(
                regex=r"^[A-Z]{3,8}$",
                message="Valyuta 3–8 ta katta lotin harfidan iborat bo‘lishi kerak.",
            )
        ],
    )
    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name="cashflow_entries",
        null=True,
        blank=True,
    )
    description = models.TextField(blank=True, default="")
    details = models.JSONField(default=dict, blank=True)
    occurred_at = models.DateTimeField(default=timezone.now, db_index=True)
    is_automatic = models.BooleanField(default=False, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="created_cashflow_entries",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-occurred_at", "-pk")
        verbose_name = "Kirim-chiqim yozuvi"
        verbose_name_plural = "Kirim-chiqim yozuvlari"
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name="payments_cashflow_positive_amount",
            ),
            models.CheckConstraint(
                condition=Q(is_automatic=False) | Q(payment__isnull=False),
                name="payments_cashflow_auto_has_payment",
            ),
            models.CheckConstraint(
                condition=Q(is_automatic=False) | Q(kind__in=("payment", "refund")),
                name="payments_cashflow_auto_kind",
            ),
            models.CheckConstraint(
                condition=~Q(kind="payment") | Q(direction="income"),
                name="payments_cashflow_payment_income",
            ),
            models.CheckConstraint(
                condition=~Q(kind="refund") | Q(direction="expense"),
                name="payments_cashflow_refund_expense",
            ),
            models.UniqueConstraint(
                fields=("payment", "kind"),
                condition=Q(is_automatic=True),
                name="payments_cashflow_unique_auto_payment_kind",
            ),
        ]

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}
        if self.is_automatic:
            if self.payment_id is None:
                errors["payment"] = "Avtomatik yozuv to‘lovga bog‘langan bo‘lishi kerak."
            if self.kind not in (self.Kind.PAYMENT, self.Kind.REFUND):
                errors["kind"] = "Avtomatik yozuv turi to‘lov yoki qaytarish bo‘lishi kerak."
        elif self.kind not in (self.Kind.MANUAL, self.Kind.ADJUSTMENT):
            errors["kind"] = "Qo‘lda yaratilgan yozuv turi manual yoki adjustment bo‘lishi kerak."
        if self.kind == self.Kind.PAYMENT and self.direction != self.Direction.INCOME:
            errors["direction"] = "To‘lov yozuvi kirim bo‘lishi kerak."
        if self.kind == self.Kind.REFUND and self.direction != self.Direction.EXPENSE:
            errors["direction"] = "Qaytarish yozuvi chiqim bo‘lishi kerak."
        if not isinstance(self.details, dict):
            errors["details"] = "Tafsilotlar JSON obyekt bo‘lishi kerak."
        if errors:
            raise ValidationError(errors)

    def __str__(self) -> str:
        return f"{self.get_direction_display()} — {self.amount} {self.currency}"
