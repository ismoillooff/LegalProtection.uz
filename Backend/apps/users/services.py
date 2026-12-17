"""Business logic for Telegram users.

Synchronous functions only — the bot layer wraps these with
``asgiref.sync.sync_to_async`` so the ORM is never touched from the event loop.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from django.db.models import F
from django.utils import timezone

from .models import TelegramUser

PHONE_RE = re.compile(r"^\+998\d{9}$")


@dataclass
class TelegramIdentity:
    """A minimal, framework-agnostic view of a Telegram user."""

    telegram_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    language_code: str | None = None


def normalize_phone(raw: str) -> str | None:
    """Return a phone in ``+998XXXXXXXXX`` form, or ``None`` if invalid."""
    if not raw:
        return None
    digits = re.sub(r"[^\d+]", "", raw.strip())
    if digits.startswith("998") and len(digits) == 12:
        digits = "+" + digits
    elif digits.startswith("8") and len(digits) == 10:  # 8XXXXXXXXX -> +998XXXXXXXXX
        digits = "+99" + digits
    elif len(digits) == 9 and digits.isdigit():  # bare national part
        digits = "+998" + digits
    return digits if PHONE_RE.match(digits) else None


def get_or_create_user_from_telegram(identity: TelegramIdentity) -> tuple[TelegramUser, bool]:
    """Create or refresh a :class:`TelegramUser` from incoming Telegram data."""
    user, created = TelegramUser.objects.get_or_create(
        telegram_id=identity.telegram_id,
        defaults={
            "username": identity.username,
            "first_name": identity.first_name,
            "last_name": identity.last_name,
            "language_code": identity.language_code,
        },
    )
    if not created:
        changed = False
        for field in ("username", "first_name", "last_name", "language_code"):
            value = getattr(identity, field)
            if value and getattr(user, field) != value:
                setattr(user, field, value)
                changed = True
        if changed:
            user.save(update_fields=["username", "first_name", "last_name", "language_code", "updated_at"])
    return user, created


def update_phone_number(user: TelegramUser, phone_number: str, verified: bool) -> TelegramUser:
    user.phone_number = phone_number
    user.is_phone_verified = verified
    user.save(update_fields=["phone_number", "is_phone_verified", "updated_at"])
    return user


def mark_user_blocked(user: TelegramUser, blocked: bool = True) -> TelegramUser:
    user.is_blocked = blocked
    user.save(update_fields=["is_blocked", "updated_at"])
    return user


def set_private_admin_mode(user: TelegramUser, enabled: bool) -> TelegramUser:
    user.private_is_admin = enabled
    user.save(update_fields=["private_is_admin", "updated_at"])
    return user


def adjust_balance(user: TelegramUser, delta: Decimal | int | str) -> TelegramUser:
    """Add (positive) or subtract (negative) from the user's balance atomically."""
    TelegramUser.objects.filter(pk=user.pk).update(balance=F("balance") + Decimal(str(delta)))
    user.refresh_from_db(fields=["balance"])
    return user


def list_recent_users(limit: int = 10) -> list[TelegramUser]:
    return list(TelegramUser.objects.order_by("-created_at")[:limit])


def get_user_by_pk(pk: int) -> TelegramUser | None:
    return TelegramUser.objects.filter(pk=pk).first()


def touch_last_seen(user: TelegramUser, when: datetime | None = None) -> None:
    user.last_seen_at = when or timezone.now()
    user.save(update_fields=["last_seen_at", "updated_at"])
