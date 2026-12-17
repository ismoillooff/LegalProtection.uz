from django.contrib import admin

from .models import (
    CaseStudy,
    ConsultationType,
    PricingPlan,
    Service,
    SiteSettings,
    SiteText,
    SocialLink,
    Video,
    WebsiteLead,
)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Brend", {"fields": ("site_name", "tagline")}),
        ("Aloqa", {"fields": ("phone", "email", "address", "working_hours", "telegram_bot")}),
        (
            "Ijtimoiy tarmoqlar",
            {
                "fields": (
                    "telegram_url",
                    "telegram_channel_id",
                    "instagram_url",
                    "youtube_url",
                )
            },
        ),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SiteText)
class SiteTextAdmin(admin.ModelAdmin):
    list_display = ("key", "short_value", "updated_at")
    search_fields = ("key", "value")
    ordering = ("key",)
    readonly_fields = ("updated_at",)

    @admin.display(description="Matn")
    def short_value(self, obj):
        return obj.value if len(obj.value) <= 100 else f"{obj.value[:97]}…"


class OrderedContentAdmin(admin.ModelAdmin):
    list_display = ("__str__", "sort_order", "is_active", "updated_at")
    list_editable = ("sort_order", "is_active")
    list_filter = ("is_active",)
    ordering = ("sort_order",)


@admin.register(SocialLink)
class SocialLinkAdmin(OrderedContentAdmin):
    list_display = ("platform", "url", "sort_order", "is_active", "updated_at")
    list_filter = ("platform", "is_active")
    search_fields = ("url",)


@admin.register(CaseStudy)
class CaseStudyAdmin(OrderedContentAdmin):
    list_display = ("title", "category", "case_date", "sort_order", "is_active", "updated_at")
    search_fields = ("title", "category", "result")


@admin.register(Service)
class ServiceAdmin(OrderedContentAdmin):
    list_display = ("name", "slug", "icon", "sort_order", "is_active", "updated_at")
    search_fields = ("name", "slug")


@admin.register(PricingPlan)
class PricingPlanAdmin(OrderedContentAdmin):
    list_display = ("name", "price", "suffix", "highlight", "sort_order", "is_active")


@admin.register(ConsultationType)
class ConsultationTypeAdmin(OrderedContentAdmin):
    list_display = ("title", "price", "sort_order", "is_active")


@admin.register(Video)
class VideoAdmin(OrderedContentAdmin):
    list_display = (
        "title",
        "youtube_id",
        "category",
        "duration",
        "featured",
        "sort_order",
        "is_active",
    )
    search_fields = ("title", "youtube_id", "category")


@admin.register(WebsiteLead)
class WebsiteLeadAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "kind",
        "phone",
        "service",
        "telegram_delivered",
        "created_at",
    )
    list_filter = ("kind", "telegram_delivered", "created_at")
    search_fields = ("name", "phone", "email", "topic", "service", "message")
    readonly_fields = (
        "kind",
        "name",
        "phone",
        "email",
        "topic",
        "message",
        "service",
        "preferred_date",
        "preferred_time",
        "telegram_delivered",
        "telegram_error",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
