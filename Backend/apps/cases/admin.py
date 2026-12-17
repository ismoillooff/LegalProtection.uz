from django.contrib import admin

from .models import Case, CaseMessage


class CaseMessageInline(admin.TabularInline):
    model = CaseMessage
    extra = 0
    fields = ("created_at", "sender_type", "message_type", "text", "caption", "file_id")
    readonly_fields = fields
    ordering = ("created_at",)
    show_change_link = True

    def has_add_permission(self, request, obj=None) -> bool:
        return False


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "user_phone",
        "status",
        "category",
        "topic_name",
        "created_at",
        "updated_at",
    )
    list_filter = ("status", "category", "created_at")
    search_fields = (
        "id",
        "topic_name",
        "user__telegram_id",
        "user__username",
        "user__phone_number",
    )
    readonly_fields = (
        "group_chat_id",
        "message_thread_id",
        "first_message_text",
        "gemini_summary",
        "gemini_category_raw",
        "created_at",
        "updated_at",
        "closed_at",
    )
    inlines = (CaseMessageInline,)

    @admin.display(description="Phone", ordering="user__phone_number")
    def user_phone(self, obj: Case) -> str:
        return obj.user.phone_number or "—"


@admin.register(CaseMessage)
class CaseMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "case", "sender_type", "message_type", "created_at")
    list_filter = ("sender_type", "message_type", "created_at")
    search_fields = ("case__id", "text", "caption")
    readonly_fields = ("raw_update", "created_at")
