"""aiogram bot / dispatcher singletons and Django bootstrap.

Importing this module guarantees ``django.setup()`` has run, so any code that
imports the bot can safely use the Django ORM (wrapped in ``sync_to_async``).
"""
from __future__ import annotations

import os

import django
from django.apps import apps as django_apps

# Ensure Django is configured before anything touches settings or the ORM.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
if not django_apps.ready:
    django.setup()

from aiogram import Bot, Dispatcher  # noqa: E402
from aiogram.client.default import DefaultBotProperties  # noqa: E402
from aiogram.enums import ParseMode  # noqa: E402
from aiogram.fsm.storage.memory import MemoryStorage  # noqa: E402
from django.conf import settings  # noqa: E402

_bot: Bot | None = None
_dispatcher: Dispatcher | None = None


def get_bot() -> Bot:
    """Return the process-wide :class:`aiogram.Bot` instance."""
    global _bot
    if _bot is None:
        if not settings.TELEGRAM_BOT_TOKEN:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is not configured in the environment.")
        _bot = Bot(
            token=settings.TELEGRAM_BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
    return _bot


def get_dispatcher() -> Dispatcher:
    """Return the configured dispatcher with all routers registered."""
    global _dispatcher
    if _dispatcher is None:
        dp = Dispatcher(storage=MemoryStorage())
        from Bot.handlers import register_handlers

        register_handlers(dp)
        _dispatcher = dp
    return _dispatcher
