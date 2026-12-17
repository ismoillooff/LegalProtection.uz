"""Run the Telegram bot in long-polling mode (local development).

Production should use the webhook view instead. Use ``setwebhook`` /
``deletewebhook`` to manage the webhook registration.
"""
from __future__ import annotations

import asyncio
import logging

from django.core.management.base import BaseCommand

logger = logging.getLogger("bot")


class Command(BaseCommand):
    help = "Run the Telegram bot using long polling (development)."

    def handle(self, *args, **options) -> None:
        from Bot.loader import get_bot, get_dispatcher

        bot = get_bot()
        dp = get_dispatcher()

        async def _run() -> None:
            # Drop any pending webhook so polling can take over cleanly.
            await bot.delete_webhook(drop_pending_updates=False)
            self.stdout.write(self.style.SUCCESS("Bot polling started. Press Ctrl+C to stop."))
            await dp.start_polling(bot)

        try:
            asyncio.run(_run())
        except (KeyboardInterrupt, SystemExit):
            self.stdout.write("Bot stopped.")
