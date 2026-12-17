"""Django async view that feeds Telegram updates into the aiogram dispatcher (TZ §19)."""
from __future__ import annotations

import json
import logging

from aiogram.types import Update
from django.conf import settings
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from Bot.loader import get_bot, get_dispatcher

logger = logging.getLogger("bot.webhook")

SECRET_HEADER = "HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN"


@csrf_exempt
@require_POST
async def telegram_webhook(request: HttpRequest) -> HttpResponse:
    # Verify the secret token Telegram echoes back (TZ §15/§19).
    if settings.TELEGRAM_WEBHOOK_SECRET:
        provided = request.META.get(SECRET_HEADER, "")
        if provided != settings.TELEGRAM_WEBHOOK_SECRET:
            logger.warning("rejected webhook call with bad secret token")
            return HttpResponse(status=403)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return HttpResponse(status=400)

    bot = get_bot()
    dp = get_dispatcher()
    update = Update.model_validate(payload, context={"bot": bot})
    try:
        await dp.feed_update(bot, update)
    except Exception:
        logger.exception("error while processing update %s", payload.get("update_id"))
        # Always 200 so Telegram does not hammer us with retries.
    return JsonResponse({"ok": True})
