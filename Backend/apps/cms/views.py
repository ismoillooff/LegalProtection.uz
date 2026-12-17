from __future__ import annotations

import json
import re
from datetime import datetime, time
from decimal import Decimal, InvalidOperation
from html import escape
from functools import wraps

from django.contrib.auth import authenticate, login, logout
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, Q, Sum
from django.http import HttpRequest, JsonResponse
from django.middleware.csrf import get_token
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from django.utils.text import slugify
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt, csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.payments.notify import send_message
from apps.payments.models import CashFlowEntry, Payment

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

YOUTUBE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
YOUTUBE_URL_PATTERNS = (
    re.compile(r"(?:youtube\.com/watch\?(?:[^#]*&)?v=)([A-Za-z0-9_-]{11})"),
    re.compile(r"(?:youtu\.be/|youtube\.com/(?:embed|shorts)/)([A-Za-z0-9_-]{11})"),
)


def _no_store(response: JsonResponse) -> JsonResponse:
    response["Cache-Control"] = "no-store, private"
    return response


def _body(request: HttpRequest) -> dict:
    try:
        payload = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValidationError("Noto'g'ri JSON yuborildi.") from exc
    if not isinstance(payload, dict):
        raise ValidationError("JSON obyekt bo'lishi kerak.")
    return payload


def _errors(exc: ValidationError) -> dict:
    if hasattr(exc, "message_dict"):
        return exc.message_dict
    return {"detail": exc.messages}


def _youtube_id(value: str) -> str:
    candidate = value.strip()
    if YOUTUBE_ID_RE.fullmatch(candidate):
        return candidate
    for pattern in YOUTUBE_URL_PATTERNS:
        match = pattern.search(candidate)
        if match:
            return match.group(1)
    raise ValidationError({"youtube_url": "YouTube URL yoki 11 belgili video ID noto'g'ri."})


def _settings_dict(obj: SiteSettings, *, include_private: bool = False) -> dict:
    data = {
        "site_name": obj.site_name,
        "tagline": obj.tagline,
        "phone": obj.phone,
        "email": obj.email,
        "address": obj.address,
        "working_hours": obj.working_hours,
        "telegram_bot": obj.telegram_bot,
        "telegram_url": obj.telegram_url,
        "instagram_url": obj.instagram_url,
        "youtube_url": obj.youtube_url,
        "updated_at": obj.updated_at.isoformat() if obj.updated_at else None,
    }
    if include_private:
        data["telegram_channel_id"] = obj.telegram_channel_id
    return data


def _case_dict(obj: CaseStudy) -> dict:
    return {
        "pk": obj.pk,
        "id": obj.pk,
        "title": obj.title,
        "category": obj.category,
        "problem": obj.problem,
        "solution": obj.solution,
        "result": obj.result,
        "date": obj.case_date.isoformat(),
        "duration": obj.duration,
        "sort_order": obj.sort_order,
        "is_active": obj.is_active,
    }


def _service_dict(obj: Service) -> dict:
    return {
        "pk": obj.pk,
        "slug": obj.slug,
        "icon": obj.icon,
        "name": obj.name,
        "short": obj.short,
        "details": obj.details,
        "sort_order": obj.sort_order,
        "is_active": obj.is_active,
    }


def _pricing_dict(obj: PricingPlan) -> dict:
    return {
        "pk": obj.pk,
        "name": obj.name,
        "price": obj.price,
        "suffix": obj.suffix,
        "description": obj.description,
        "features": obj.features,
        "highlight": obj.highlight,
        "sort_order": obj.sort_order,
        "is_active": obj.is_active,
    }


def _consultation_dict(obj: ConsultationType) -> dict:
    return {
        "pk": obj.pk,
        "title": obj.title,
        "desc": obj.description,
        "price": obj.price,
        "sort_order": obj.sort_order,
        "is_active": obj.is_active,
    }


def _social_dict(obj: SocialLink) -> dict:
    return {
        "pk": obj.pk,
        "platform": obj.platform,
        "platform_label": obj.get_platform_display(),
        "url": obj.url,
        "sort_order": obj.sort_order,
        "is_active": obj.is_active,
    }


def _video_dict(obj: Video) -> dict:
    return {
        "pk": obj.pk,
        "id": obj.youtube_id,
        "youtube_id": obj.youtube_id,
        "youtube_url": f"https://www.youtube.com/watch?v={obj.youtube_id}",
        "title": obj.title,
        "category": obj.category,
        "duration": obj.duration,
        "description": obj.description,
        "featured": obj.featured,
        "sort_order": obj.sort_order,
        "is_active": obj.is_active,
    }


def _texts_dict() -> dict[str, str]:
    return dict(SiteText.objects.order_by("key").values_list("key", "value"))


RESOURCE_CONFIG = {
    "social_links": {
        "model": SocialLink,
        "serializer": _social_dict,
        "fields": ("platform", "url", "sort_order", "is_active"),
    },
    "cases": {
        "model": CaseStudy,
        "serializer": _case_dict,
        "fields": ("title", "category", "problem", "solution", "result", "duration", "sort_order", "is_active"),
    },
    "services": {
        "model": Service,
        "serializer": _service_dict,
        "fields": ("slug", "icon", "name", "short", "details", "sort_order", "is_active"),
    },
    "pricing": {
        "model": PricingPlan,
        "serializer": _pricing_dict,
        "fields": ("name", "price", "suffix", "description", "features", "highlight", "sort_order", "is_active"),
    },
    "consultations": {
        "model": ConsultationType,
        "serializer": _consultation_dict,
        "fields": ("title", "description", "price", "sort_order", "is_active"),
    },
    "videos": {
        "model": Video,
        "serializer": _video_dict,
        "fields": (
            "youtube_id",
            "title",
            "category",
            "duration",
            "description",
            "featured",
            "sort_order",
            "is_active",
        ),
    },
}


def _content(active_only: bool) -> dict:
    settings_obj = SiteSettings.load()

    def items(resource: str) -> list[dict]:
        config = RESOURCE_CONFIG[resource]
        queryset = config["model"].objects.all()
        if active_only:
            queryset = queryset.filter(is_active=True)
        return [config["serializer"](obj) for obj in queryset]

    return {
        "settings": _settings_dict(settings_obj, include_private=not active_only),
        "texts": _texts_dict(),
        "social_links": items("social_links"),
        "cases": items("cases"),
        "services": items("services"),
        "pricing": items("pricing"),
        "consultations": items("consultations"),
        "videos": items("videos"),
    }


def staff_required(view):
    @wraps(view)
    def wrapped(request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return _no_store(JsonResponse({"detail": "Avval tizimga kiring."}, status=401))
        if not request.user.is_staff:
            return _no_store(JsonResponse({"detail": "Ruxsat yetarli emas."}, status=403))
        return view(request, *args, **kwargs)

    return wrapped


@require_GET
def public_content(request: HttpRequest) -> JsonResponse:
    response = JsonResponse(_content(active_only=True))
    response["Cache-Control"] = "no-cache, max-age=0, must-revalidate"
    return response


def _lead_message(lead: WebsiteLead) -> str:
    lines = [
        "🔔 <b>Yangi sayt murojaati</b>",
        "",
        f"📌 <b>Turi:</b> {escape(lead.get_kind_display())}",
        f"👤 <b>Ism:</b> {escape(lead.name)}",
        f"📞 <b>Telefon:</b> {escape(lead.phone)}",
    ]
    if lead.email:
        lines.append(f"✉️ <b>Email:</b> {escape(lead.email)}")
    if lead.topic:
        lines.append(f"📂 <b>Mavzu:</b> {escape(lead.topic)}")
    if lead.service:
        lines.append(f"⚖️ <b>Xizmat:</b> {escape(lead.service)}")
    if lead.preferred_date:
        lines.append(f"📅 <b>Sana:</b> {lead.preferred_date.isoformat()}")
    if lead.preferred_time:
        lines.append(f"🕐 <b>Vaqt:</b> {escape(lead.preferred_time)}")
    if lead.message:
        lines.extend(("", f"💬 <b>Izoh:</b>\n{escape(lead.message)}"))
    lines.extend(("", "🌐 <i>legalprotection.uz saytidan yuborildi</i>"))
    return "\n".join(lines)


@csrf_exempt
@require_POST
def create_lead(request: HttpRequest) -> JsonResponse:
    try:
        payload = _body(request)
        kind = str(payload.get("kind", "")).strip()
        if kind not in WebsiteLead.Kind.values:
            raise ValidationError({"kind": "Murojaat turi noto‘g‘ri."})

        lead = WebsiteLead(
            kind=kind,
            name=str(payload.get("name", "")).strip(),
            phone=str(payload.get("phone", "")).strip(),
            email=str(payload.get("email", "")).strip(),
            topic=str(payload.get("topic", "")).strip(),
            message=str(payload.get("message") or payload.get("notes") or "").strip(),
            service=str(payload.get("service", "")).strip(),
            preferred_date=payload.get("preferred_date") or None,
            preferred_time=str(payload.get("preferred_time", "")).strip(),
        )
        if len(lead.name) < 2:
            raise ValidationError({"name": "Ism kamida 2 ta belgidan iborat bo‘lishi kerak."})
        if len(lead.phone) < 7:
            raise ValidationError({"phone": "Telefon raqami noto‘g‘ri."})
        if kind == WebsiteLead.Kind.CONTACT and len(lead.message) < 5:
            raise ValidationError({"message": "Xabar kamida 5 ta belgidan iborat bo‘lishi kerak."})
        if kind == WebsiteLead.Kind.BOOKING:
            if not lead.service:
                raise ValidationError({"service": "Xizmatni tanlang."})
            if not lead.preferred_date or not lead.preferred_time:
                raise ValidationError({"preferred_date": "Bron sanasi va vaqtini tanlang."})
        lead.full_clean()
        lead.save()
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))

    channel_id = SiteSettings.load().telegram_channel_id.strip()
    if not channel_id:
        lead.telegram_error = "Telegram kanal ID admin panelda kiritilmagan."
        lead.save(update_fields=("telegram_error",))
        return _no_store(
            JsonResponse(
                {"detail": "Murojaat saqlandi, ammo Telegram kanal sozlanmagan."},
                status=503,
            )
        )

    result = send_message(channel_id, _lead_message(lead))
    if not result or not result.get("ok"):
        lead.telegram_error = "Telegram Bot API xabarni qabul qilmadi."
        lead.save(update_fields=("telegram_error",))
        return _no_store(
            JsonResponse(
                {"detail": "Murojaat saqlandi, ammo Telegram’ga yuborilmadi."},
                status=502,
            )
        )

    lead.telegram_delivered = True
    lead.telegram_error = ""
    lead.save(update_fields=("telegram_delivered", "telegram_error"))
    return _no_store(JsonResponse({"ok": True}, status=201))


@never_cache
@ensure_csrf_cookie
@require_GET
def session_view(request: HttpRequest) -> JsonResponse:
    return _no_store(
        JsonResponse(
            {
                "authenticated": request.user.is_authenticated and request.user.is_staff,
                "username": request.user.get_username() if request.user.is_authenticated else "",
                "csrf_token": get_token(request),
            }
        )
    )


@never_cache
@csrf_protect
@require_POST
def login_view(request: HttpRequest) -> JsonResponse:
    try:
        payload = _body(request)
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))

    user = authenticate(
        request,
        username=str(payload.get("username", "")).strip(),
        password=str(payload.get("password", "")),
    )
    if user is None or not user.is_staff:
        return _no_store(JsonResponse({"detail": "Login yoki parol noto'g'ri."}, status=400))
    login(request, user)
    return _no_store(JsonResponse({"authenticated": True, "username": user.get_username()}))


@never_cache
@csrf_protect
@require_POST
@staff_required
def logout_view(request: HttpRequest) -> JsonResponse:
    logout(request)
    return _no_store(JsonResponse({"authenticated": False}))


@never_cache
@require_GET
@staff_required
def admin_data(request: HttpRequest) -> JsonResponse:
    return _no_store(JsonResponse(_content(active_only=False)))


@never_cache
@csrf_protect
@require_http_methods(["GET", "PATCH"])
@staff_required
def admin_settings(request: HttpRequest) -> JsonResponse:
    obj = SiteSettings.load()
    if request.method == "GET":
        return _no_store(JsonResponse(_settings_dict(obj, include_private=True)))

    try:
        payload = _body(request)
        allowed = {
            "site_name",
            "tagline",
            "phone",
            "email",
            "address",
            "working_hours",
            "telegram_bot",
            "telegram_url",
            "instagram_url",
            "youtube_url",
            "telegram_channel_id",
        }
        for field in allowed:
            if field in payload:
                setattr(obj, field, payload[field])
        obj.full_clean()
        obj.save()
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))
    return _no_store(JsonResponse(_settings_dict(obj, include_private=True)))


@never_cache
@csrf_protect
@require_http_methods(["GET", "PATCH"])
@staff_required
def admin_texts(request: HttpRequest) -> JsonResponse:
    """Read and atomically upsert the frontend text override dictionary."""

    if request.method == "GET":
        return _no_store(JsonResponse({"texts": _texts_dict()}))

    try:
        payload = _body(request)
        texts = payload.get("texts")
        if not isinstance(texts, dict):
            raise ValidationError({"texts": "Matnlar key/value JSON obyekti bo‘lishi kerak."})
        if len(texts) > 2000:
            raise ValidationError({"texts": "Bir so‘rovda ko‘pi bilan 2000 ta matn yuborish mumkin."})

        normalized: dict[str, str] = {}
        field_errors: dict[str, list[str]] = {}
        for raw_key, raw_value in texts.items():
            if not isinstance(raw_key, str):
                field_errors[str(raw_key)] = ["Kalit matn bo‘lishi kerak."]
                continue
            key = raw_key.strip()
            if not isinstance(raw_value, str):
                field_errors[key or raw_key] = ["Qiymat matn bo‘lishi kerak."]
                continue
            if len(raw_value) > 50_000:
                field_errors[key or raw_key] = ["Qiymat 50 000 belgidan oshmasligi kerak."]
                continue
            if key in normalized:
                field_errors[key] = ["Takroriy kalit yuborildi."]
                continue
            candidate = SiteText(key=key, value=raw_value)
            try:
                candidate.full_clean(validate_unique=False, validate_constraints=False)
            except ValidationError as exc:
                messages = []
                for values in exc.message_dict.values():
                    messages.extend(values)
                field_errors[key or raw_key] = messages
                continue
            normalized[key] = raw_value

        if field_errors:
            return _no_store(JsonResponse({"texts": field_errors}, status=400))

        with transaction.atomic():
            for key, value in normalized.items():
                SiteText.objects.update_or_create(key=key, defaults={"value": value})
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))
    except IntegrityError:
        return _no_store(JsonResponse({"detail": "Matnlarni saqlashda ziddiyat yuz berdi."}, status=409))

    return _no_store(JsonResponse({"texts": _texts_dict()}))


def _choice_items(choices) -> list[dict]:
    return [{"value": value, "label": str(label)} for value, label in choices]


def _iso(value) -> str | None:
    return value.isoformat() if value else None


def _payment_dict(payment: Payment) -> dict:
    case = payment.case
    user = case.user
    return {
        "id": payment.pk,
        "amount": payment.amount,
        "currency": payment.currency,
        "status": payment.status,
        "status_label": payment.get_status_display(),
        "provider": payment.provider,
        "provider_label": payment.get_provider_display(),
        "provider_transaction_id": payment.provider_transaction_id,
        "payload": payment.payload,
        "created_at": _iso(payment.created_at),
        "paid_at": _iso(payment.paid_at),
        "cancelled_at": _iso(payment.cancelled_at),
        "case": {
            "id": case.pk,
            "status": case.status,
            "status_label": case.get_status_display(),
            "category": case.category,
            "category_label": case.get_category_display() if case.category else None,
            "topic_name": case.topic_name,
            "group_chat_id": case.group_chat_id,
            "message_thread_id": case.message_thread_id,
            "created_at": _iso(case.created_at),
            "updated_at": _iso(case.updated_at),
        },
        "user": {
            "id": user.pk,
            "telegram_id": user.telegram_id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "display_name": user.display_name,
            "phone_number": user.phone_number,
            "is_vip": user.is_vip,
        },
        "transactions": {
            "payme": [
                {
                    "id": item.pk,
                    "transaction_id": item.transaction_id,
                    "amount": item.amount,
                    "state": item.state,
                    "reason": item.reason,
                    "create_time": item.create_time,
                    "perform_time": item.perform_time,
                    "cancel_time": item.cancel_time,
                    "fiscal_payload": item.fiscal_payload,
                    "created_at": _iso(item.created_at),
                }
                for item in payment.payme_transactions.all()
            ],
            "click": [
                {
                    "id": item.pk,
                    "click_trans_id": item.click_trans_id,
                    "click_paydoc_id": item.click_paydoc_id,
                    "merchant_prepare_id": item.merchant_prepare_id,
                    "amount": item.amount,
                    "state": item.state,
                    "error": item.error,
                    "error_note": item.error_note,
                    "sign_time": item.sign_time,
                    "raw_payload": item.raw_payload,
                    "created_at": _iso(item.created_at),
                    "completed_at": _iso(item.completed_at),
                    "cancelled_at": _iso(item.cancelled_at),
                }
                for item in payment.click_transactions.all()
            ],
        },
    }


def _cashflow_dict(entry: CashFlowEntry) -> dict:
    creator = entry.created_by
    return {
        "id": entry.pk,
        "direction": entry.direction,
        "direction_label": entry.get_direction_display(),
        "kind": entry.kind,
        "kind_label": entry.get_kind_display(),
        "is_automatic": entry.is_automatic,
        "payment_id": entry.payment_id,
        "amount": entry.amount,
        "currency": entry.currency,
        "description": entry.description,
        "occurred_at": _iso(entry.occurred_at),
        "details": entry.details,
        "created_at": _iso(entry.created_at),
        "updated_at": _iso(entry.updated_at),
        "created_by": (
            {"id": creator.pk, "username": creator.get_username()} if creator else None
        ),
    }


def _query_choice(request: HttpRequest, name: str, choices) -> str:
    value = request.GET.get(name, "").strip()
    if value and value not in {item[0] for item in choices}:
        raise ValidationError({name: "Filtr qiymati noto‘g‘ri."})
    return value


def _query_positive_int(request: HttpRequest, name: str, default: int, maximum: int) -> int:
    raw = request.GET.get(name)
    if raw in (None, ""):
        return default
    try:
        value = int(raw)
    except (TypeError, ValueError) as exc:
        raise ValidationError({name: "Musbat butun son kiriting."}) from exc
    if value < 1 or value > maximum:
        raise ValidationError({name: f"Qiymat 1 dan {maximum} gacha bo‘lishi kerak."})
    return value


def _query_dates(request: HttpRequest):
    date_from_raw = request.GET.get("date_from", "").strip()
    date_to_raw = request.GET.get("date_to", "").strip()
    date_from = parse_date(date_from_raw) if date_from_raw else None
    date_to = parse_date(date_to_raw) if date_to_raw else None
    if date_from_raw and date_from is None:
        raise ValidationError({"date_from": "Sana YYYY-MM-DD formatida bo‘lishi kerak."})
    if date_to_raw and date_to is None:
        raise ValidationError({"date_to": "Sana YYYY-MM-DD formatida bo‘lishi kerak."})
    if date_from and date_to and date_from > date_to:
        raise ValidationError({"date_to": "Yakuniy sana boshlanish sanasidan oldin bo‘lishi mumkin emas."})
    return date_from, date_to


def _paginate(queryset, *, page_number: int, page_size: int, serializer) -> dict:
    paginator = Paginator(queryset, page_size)
    page_obj = paginator.get_page(page_number)
    return {
        "items": [serializer(item) for item in page_obj.object_list],
        "pagination": {
            "page": page_obj.number,
            "page_size": page_size,
            "total": paginator.count,
            "pages": paginator.num_pages,
            "has_next": page_obj.has_next(),
            "has_previous": page_obj.has_previous(),
        },
    }


def _breakdown(queryset, field: str, choices) -> list[dict]:
    aggregates = {
        row[field]: row
        for row in queryset.values(field).annotate(count=Count("pk"), total=Sum("amount"))
    }
    return [
        {
            "value": value,
            "label": str(label),
            "count": aggregates.get(value, {}).get("count", 0),
            "total": aggregates.get(value, {}).get("total") or Decimal("0.00"),
        }
        for value, label in choices
    ]


@never_cache
@require_GET
@staff_required
def admin_finance(request: HttpRequest) -> JsonResponse:
    try:
        page = _query_positive_int(request, "page", 1, 1_000_000)
        payment_page = _query_positive_int(request, "payment_page", page, 1_000_000)
        entry_page = _query_positive_int(request, "entry_page", page, 1_000_000)
        page_size = _query_positive_int(request, "page_size", 20, 100)
        status = _query_choice(request, "status", Payment.Status.choices)
        provider = _query_choice(request, "provider", Payment.Provider.choices)
        direction = _query_choice(request, "direction", CashFlowEntry.Direction.choices)
        kind = _query_choice(request, "kind", CashFlowEntry.Kind.choices)
        date_from, date_to = _query_dates(request)
        query = request.GET.get("q", "").strip()[:200]
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))

    payment_base = Payment.objects.all()
    entry_base = CashFlowEntry.objects.all()
    if date_from:
        payment_base = payment_base.filter(created_at__date__gte=date_from)
        entry_base = entry_base.filter(occurred_at__date__gte=date_from)
    if date_to:
        payment_base = payment_base.filter(created_at__date__lte=date_to)
        entry_base = entry_base.filter(occurred_at__date__lte=date_to)

    payments = payment_base
    entries = entry_base
    if status:
        payments = payments.filter(status=status)
    if provider:
        payments = payments.filter(provider=provider)
    if direction:
        entries = entries.filter(direction=direction)
    if kind:
        entries = entries.filter(kind=kind)
    if query:
        payment_query = (
            Q(provider_transaction_id__icontains=query)
            | Q(case__topic_name__icontains=query)
            | Q(case__user__username__icontains=query)
            | Q(case__user__first_name__icontains=query)
            | Q(case__user__last_name__icontains=query)
            | Q(case__user__phone_number__icontains=query)
        )
        entry_query = (
            Q(description__icontains=query)
            | Q(payment__provider_transaction_id__icontains=query)
            | Q(payment__case__topic_name__icontains=query)
        )
        if query.lstrip("-").isdigit():
            payment_query |= (
                Q(pk=int(query))
                | Q(case_id=int(query))
                | Q(case__user__telegram_id=int(query))
            )
            entry_query |= Q(pk=int(query)) | Q(payment_id=int(query))
        payments = payments.filter(payment_query)
        entries = entries.filter(entry_query)

    summary_values = entry_base.aggregate(
        income=Sum("amount", filter=Q(direction=CashFlowEntry.Direction.INCOME)),
        expense=Sum("amount", filter=Q(direction=CashFlowEntry.Direction.EXPENSE)),
    )
    income = summary_values["income"] or Decimal("0.00")
    expense = summary_values["expense"] or Decimal("0.00")

    payment_page_data = _paginate(
        payments.select_related("case", "case__user").prefetch_related(
            "payme_transactions", "click_transactions"
        ),
        page_number=payment_page,
        page_size=page_size,
        serializer=_payment_dict,
    )
    entry_page_data = _paginate(
        entries.select_related("created_by", "payment"),
        page_number=entry_page,
        page_size=page_size,
        serializer=_cashflow_dict,
    )

    response = {
        "summary": {
            "income": income,
            "expense": expense,
            "net": income - expense,
            "currency": "UZS",
            "payments_count": payment_base.count(),
            "entries_count": entry_base.count(),
        },
        "breakdowns": {
            "payment_status": _breakdown(payment_base, "status", Payment.Status.choices),
            "payment_provider": _breakdown(payment_base, "provider", Payment.Provider.choices),
            "cashflow_direction": _breakdown(
                entry_base, "direction", CashFlowEntry.Direction.choices
            ),
            "cashflow_kind": _breakdown(entry_base, "kind", CashFlowEntry.Kind.choices),
        },
        "payments": payment_page_data,
        "entries": entry_page_data,
        "filters": {
            "statuses": _choice_items(Payment.Status.choices),
            "providers": _choice_items(Payment.Provider.choices),
            "directions": _choice_items(CashFlowEntry.Direction.choices),
            "kinds": _choice_items(CashFlowEntry.Kind.choices),
        },
    }
    return _no_store(JsonResponse(response))


MANUAL_ENTRY_FIELDS = {
    "direction",
    "kind",
    "amount",
    "currency",
    "description",
    "occurred_at",
    "details",
}


def _manual_entry_data(payload: dict, *, creating: bool) -> dict:
    forbidden = {"payment", "payment_id", "is_automatic", "created_by"}.intersection(payload)
    unknown = set(payload).difference(MANUAL_ENTRY_FIELDS).difference(forbidden)
    errors: dict[str, str] = {}
    if forbidden:
        errors["detail"] = "Avtomatik yoki bog‘langan to‘lov maydonlarini o‘zgartirib bo‘lmaydi."
    if unknown:
        errors["fields"] = f"Noma’lum maydonlar: {', '.join(sorted(unknown))}."

    data: dict = {}
    if "direction" in payload or creating:
        direction = str(payload.get("direction", "")).strip()
        if direction not in CashFlowEntry.Direction.values:
            errors["direction"] = "Kirim yoki chiqim turini tanlang."
        else:
            data["direction"] = direction
    if "kind" in payload or creating:
        kind = str(payload.get("kind") or CashFlowEntry.Kind.MANUAL).strip()
        if kind not in (CashFlowEntry.Kind.MANUAL, CashFlowEntry.Kind.ADJUSTMENT):
            errors["kind"] = "Qo‘lda yozuv turi manual yoki adjustment bo‘lishi kerak."
        else:
            data["kind"] = kind
    if "amount" in payload or creating:
        try:
            amount = Decimal(str(payload.get("amount", "")))
            if not amount.is_finite() or amount <= 0:
                raise InvalidOperation
            data["amount"] = amount
        except (InvalidOperation, TypeError, ValueError):
            errors["amount"] = "Miqdor 0 dan katta son bo‘lishi kerak."
    if "currency" in payload or creating:
        data["currency"] = str(payload.get("currency") or "UZS").strip().upper()
    if "description" in payload or creating:
        description = str(payload.get("description", "")).strip()
        if not description:
            errors["description"] = "Izoh majburiy."
        elif len(description) > 10_000:
            errors["description"] = "Izoh 10 000 belgidan oshmasligi kerak."
        else:
            data["description"] = description
    if "occurred_at" in payload:
        raw_occurred_at = payload.get("occurred_at")
        parsed = parse_datetime(str(raw_occurred_at)) if raw_occurred_at else None
        if parsed is None and raw_occurred_at:
            parsed_date = parse_date(str(raw_occurred_at))
            if parsed_date:
                parsed = datetime.combine(parsed_date, time.min)
        if parsed is None:
            errors["occurred_at"] = "Sana-vaqt ISO 8601 formatida bo‘lishi kerak."
        else:
            if timezone.is_naive(parsed):
                parsed = timezone.make_aware(parsed, timezone.get_current_timezone())
            data["occurred_at"] = parsed
    elif creating:
        data["occurred_at"] = timezone.now()
    if "details" in payload:
        details = payload.get("details")
        if not isinstance(details, dict):
            errors["details"] = "Tafsilotlar JSON obyekt bo‘lishi kerak."
        else:
            data["details"] = details
    elif creating:
        data["details"] = {}

    if errors:
        raise ValidationError(errors)
    return data


@never_cache
@csrf_protect
@require_POST
@staff_required
def admin_finance_entries(request: HttpRequest) -> JsonResponse:
    try:
        data = _manual_entry_data(_body(request), creating=True)
        entry = CashFlowEntry(
            **data,
            is_automatic=False,
            payment=None,
            created_by=request.user,
        )
        entry.full_clean()
        entry.save()
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))
    except IntegrityError:
        return _no_store(JsonResponse({"detail": "Kirim-chiqim yozuvini saqlab bo‘lmadi."}, status=409))
    return _no_store(JsonResponse(_cashflow_dict(entry), status=201))


@never_cache
@csrf_protect
@require_http_methods(["PATCH", "DELETE"])
@staff_required
def admin_finance_entry_detail(request: HttpRequest, pk: int) -> JsonResponse:
    try:
        entry = CashFlowEntry.objects.select_related("created_by", "payment").get(pk=pk)
    except CashFlowEntry.DoesNotExist:
        return _no_store(JsonResponse({"detail": "Kirim-chiqim yozuvi topilmadi."}, status=404))
    if entry.is_automatic:
        return _no_store(
            JsonResponse({"detail": "Avtomatik moliyaviy yozuvni o‘zgartirib yoki o‘chirib bo‘lmaydi."}, status=403)
        )
    if request.method == "DELETE":
        entry.delete()
        return _no_store(JsonResponse({"deleted": True, "id": pk}))

    try:
        data = _manual_entry_data(_body(request), creating=False)
        for field, value in data.items():
            setattr(entry, field, value)
        entry.full_clean()
        entry.save()
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))
    except IntegrityError:
        return _no_store(JsonResponse({"detail": "Kirim-chiqim yozuvini saqlab bo‘lmadi."}, status=409))
    return _no_store(JsonResponse(_cashflow_dict(entry)))


def _normalize_payload(resource: str, payload: dict, *, creating: bool) -> dict:
    config = RESOURCE_CONFIG[resource]
    data = {field: payload[field] for field in config["fields"] if field in payload}

    if resource == "cases" and "date" in payload:
        data["case_date"] = payload["date"]
    if resource == "consultations" and "desc" in payload:
        data["description"] = payload["desc"]
    if resource == "videos":
        source = payload.get("youtube_url") or payload.get("youtube_id") or payload.get("id")
        if source:
            data["youtube_id"] = _youtube_id(str(source))
    if resource == "services" and creating and not data.get("slug"):
        data["slug"] = slugify(str(data.get("name", "")), allow_unicode=False)[:100]

    for list_field in ("details", "features"):
        if list_field in data:
            value = data[list_field]
            if isinstance(value, str):
                value = [line.strip() for line in value.splitlines() if line.strip()]
            if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
                raise ValidationError({list_field: "Matnlar ro'yxati bo'lishi kerak."})
            data[list_field] = value
    return data


@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
@staff_required
def admin_collection(request: HttpRequest, resource: str) -> JsonResponse:
    config = RESOURCE_CONFIG.get(resource)
    if config is None:
        return _no_store(JsonResponse({"detail": "Noma'lum bo'lim."}, status=404))
    if request.method == "GET":
        return _no_store(
            JsonResponse({"items": [config["serializer"](obj) for obj in config["model"].objects.all()]})
        )

    try:
        payload = _body(request)
        data = _normalize_payload(resource, payload, creating=True)
        obj = config["model"](**data)
        with transaction.atomic():
            if resource == "videos" and data.get("featured"):
                Video.objects.update(featured=False)
            obj.full_clean()
            obj.save()
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))
    except IntegrityError:
        return _no_store(JsonResponse({"detail": "Bu qiymat allaqachon mavjud."}, status=409))
    return _no_store(JsonResponse(config["serializer"](obj), status=201))


@never_cache
@csrf_protect
@require_http_methods(["PATCH", "DELETE"])
@staff_required
def admin_detail(request: HttpRequest, resource: str, pk: int) -> JsonResponse:
    config = RESOURCE_CONFIG.get(resource)
    if config is None:
        return _no_store(JsonResponse({"detail": "Noma'lum bo'lim."}, status=404))
    try:
        obj = config["model"].objects.get(pk=pk)
    except config["model"].DoesNotExist:
        return _no_store(JsonResponse({"detail": "Ma'lumot topilmadi."}, status=404))

    if request.method == "DELETE":
        obj.delete()
        return _no_store(JsonResponse({"deleted": True, "pk": pk}))

    try:
        data = _normalize_payload(resource, _body(request), creating=False)
        for field, value in data.items():
            setattr(obj, field, value)
        with transaction.atomic():
            if resource == "videos" and data.get("featured"):
                Video.objects.exclude(pk=obj.pk).update(featured=False)
            obj.full_clean()
            obj.save()
    except ValidationError as exc:
        return _no_store(JsonResponse(_errors(exc), status=400))
    except IntegrityError:
        return _no_store(JsonResponse({"detail": "Bu qiymat allaqachon mavjud."}, status=409))
    return _no_store(JsonResponse(config["serializer"](obj)))
