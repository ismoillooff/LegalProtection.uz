"""Admin/staff access helpers."""
from __future__ import annotations

from django.conf import settings

from apps.users.models import TelegramUser


def is_admin(user_id: int | None) -> bool:
    return user_id is not None and user_id in set(settings.TELEGRAM_ADMIN_IDS)


def is_private_admin(user_id: int | None) -> bool:
    """True when a configured admin should be treated as admin in private chat."""
    if not is_admin(user_id):
        return False
    user = TelegramUser.objects.filter(telegram_id=user_id).only("private_is_admin").first()
    return True if user is None else user.private_is_admin
