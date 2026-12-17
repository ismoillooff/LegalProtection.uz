"""Payment provider webhook endpoints (Click + Payme)."""
from __future__ import annotations

import json
import logging
from urllib.parse import parse_qs

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from .providers import click, payme

logger = logging.getLogger("bot.payments.webhook")


def _click_params(request: HttpRequest) -> dict:
    """Read Click callbacks from form, query-string, JSON, or raw urlencoded body."""
    if request.POST:
        return request.POST.dict()
    if request.GET:
        return request.GET.dict()
    try:
        body = request.body.decode("utf-8")
    except UnicodeDecodeError:
        return {}
    if not body:
        return {}
    try:
        payload = json.loads(body)
    except ValueError:
        parsed = parse_qs(body, keep_blank_values=True)
        return {key: values[-1] if values else "" for key, values in parsed.items()}
    return payload if isinstance(payload, dict) else {}


# Click hits these with POST during payment; some Click validators probe with
# GET when you save the Service URLs, so accept both (GET on empty params just
# returns a harmless JSON error, which satisfies the validator).
@csrf_exempt
@require_http_methods(["GET", "POST"])
def click_prepare(request: HttpRequest) -> JsonResponse:
    return JsonResponse(click.handle_prepare(_click_params(request)))


@csrf_exempt
@require_http_methods(["GET", "POST"])
def click_complete(request: HttpRequest) -> JsonResponse:
    return JsonResponse(click.handle_complete(_click_params(request)))


@csrf_exempt
@require_POST
def payme_endpoint(request: HttpRequest) -> JsonResponse:
    try:
        body = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": {"code": payme.ERR_PARSE, "message": "Parse error"}, "id": None})
    auth_header = request.META.get("HTTP_AUTHORIZATION")
    return JsonResponse(payme.handle(body, auth_header))
