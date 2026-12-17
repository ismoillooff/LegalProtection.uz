"""Remove the Telegram webhook (e.g. to switch back to polling)."""
from __future__ import annotations

import asyncio

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Delete the Telegram webhook."

    def handle(self, *args, **options) -> None:
        from Bot.loader import get_bot

        bot = get_bot()

        async def _run() -> None:
            await bot.delete_webhook(drop_pending_updates=False)

        asyncio.run(_run())
        self.stdout.write(self.style.SUCCESS("Webhook deleted."))
