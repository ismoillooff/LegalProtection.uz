from django.contrib import admin

from .models import TelegramUser


@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = (
        "telegram_id",
        "display_name",
        "phone_number",
        "balance",
        "is_vip",
        "is_phone_verified",
        "is_blocked",
        "created_at",
        "last_seen_at",
    )
    list_filter = ("is_vip", "is_phone_verified", "is_blocked", "language_code")
    search_fields = ("telegram_id", "username", "first_name", "last_name", "phone_number")
    readonly_fields = ("created_at", "updated_at", "last_seen_at")
