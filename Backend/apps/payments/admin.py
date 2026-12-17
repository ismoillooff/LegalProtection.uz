from django.contrib import admin

from .models import CashFlowEntry, ClickTransaction, Payment, PaymeTransaction


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "case", "provider", "amount", "currency", "status", "created_at", "paid_at")
    list_filter = ("provider", "status", "currency", "created_at")
    search_fields = ("id", "case__id", "provider_transaction_id")
    readonly_fields = ("payload", "created_at", "paid_at", "cancelled_at")


@admin.register(PaymeTransaction)
class PaymeTransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "transaction_id", "payment", "state", "amount", "created_at")
    list_filter = ("state", "created_at")
    search_fields = ("transaction_id", "payment__id")
    readonly_fields = ("create_time", "perform_time", "cancel_time", "fiscal_payload", "created_at")


@admin.register(ClickTransaction)
class ClickTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "click_trans_id",
        "payment",
        "merchant_prepare_id",
        "amount",
        "state",
        "error",
        "created_at",
        "completed_at",
    )
    list_filter = ("state", "error", "created_at")
    search_fields = ("click_trans_id", "click_paydoc_id", "payment__id", "merchant_prepare_id")
    readonly_fields = ("raw_payload", "created_at", "completed_at", "cancelled_at")


@admin.register(CashFlowEntry)
class CashFlowEntryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "occurred_at",
        "direction",
        "kind",
        "amount",
        "currency",
        "payment",
        "is_automatic",
        "created_by",
    )
    list_filter = ("direction", "kind", "currency", "is_automatic", "occurred_at")
    search_fields = ("description", "payment__id", "payment__provider_transaction_id")
    readonly_fields = ("is_automatic", "payment", "details", "created_at", "updated_at")
    date_hierarchy = "occurred_at"

    def has_delete_permission(self, request, obj=None):
        return obj is None or not obj.is_automatic

    def get_readonly_fields(self, request, obj=None):
        fields = list(super().get_readonly_fields(request, obj))
        if obj and obj.is_automatic:
            fields.extend(("direction", "kind", "amount", "currency", "description", "occurred_at", "created_by"))
        return tuple(fields)
