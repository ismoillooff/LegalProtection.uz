"""Root URL configuration."""
from django.contrib import admin
from django.urls import include, path

from apps.payments.views import click_complete, click_prepare, payme_endpoint
from Bot.webhook import telegram_webhook

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/cms/", include("apps.cms.urls")),
    path("telegram/webhook/", telegram_webhook, name="telegram-webhook"),
    path("payments/click/prepare/", click_prepare, name="click-prepare"),
    path("payments/click/prepare", click_prepare, name="click-prepare-no-slash"),
    path("payments/click/complete/", click_complete, name="click-complete"),
    path("payments/click/complete", click_complete, name="click-complete-no-slash"),
    path("payments/payme/", payme_endpoint, name="payme-endpoint"),
]
