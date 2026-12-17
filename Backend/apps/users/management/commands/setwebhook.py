"""Register the Telegram webhook from TELEGRAM_WEBHOOK_URL (production)."""
from __future__ import annotations

import asyncio

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Set the Telegram webhook to TELEGRAM_WEBHOOK_URL."

    def handle(self, *args, **options) -> None:
        if not settings.TELEGRAM_WEBHOOK_URL:
            raise CommandError("TELEGRAM_WEBHOOK_URL is not configured.")

        from Bot.loader import get_bot

        bot = get_bot()

        async def _run() -> None:
            await bot.set_webhook(
                url=settings.TELEGRAM_WEBHOOK_URL,
                secret_token=settings.TELEGRAM_WEBHOOK_SECRET or None,
                drop_pending_updates=True,
                allowed_updates=["message", "edited_message", "callback_query"],
            )

        asyncio.run(_run())
        self.stdout.write(self.style.SUCCESS(f"Webhook set to {settings.TELEGRAM_WEBHOOK_URL}"))


