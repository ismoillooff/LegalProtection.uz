"""Synchronous Telegram notifications for payment webhooks.

Webhooks run inside the Django WSGI process (no aiogram event loop), so we call
the Bot API directly over HTTP instead of going through aiogram.
"""
from __future__ import annotations

import json
import logging
import threading
import urllib.request

from django.conf import settings

logger = logging.getLogger("bot.payments.notify")


def _call(method: str, payload: dict) -> dict | None:
    if not settings.TELEGRAM_BOT_TOKEN:
        return None
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/{method}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        logger.exception("Telegram %s failed", method)
        return None


def send_message(chat_id: int, text: str, message_thread_id: int | None = None) -> dict | None:
    payload: dict = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if message_thread_id:
        payload["message_thread_id"] = message_thread_id
    return _call("sendMessage", payload)


def send_message_async(chat_id: int, text: str, message_thread_id: int | None = None) -> threading.Thread:
    thread = threading.Thread(
        target=send_message,
        args=(chat_id, text, message_thread_id),
        daemon=True,
    )
    thread.start()
    return thread
