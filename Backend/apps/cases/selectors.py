"""Read-only queries for cases."""
from __future__ import annotations

from apps.users.models import TelegramUser

from .models import ACTIVE_STATUSES, Case


def get_active_case(user: TelegramUser) -> Case | None:
    """Return the user's most recent still-open case, if any."""
    return (
        Case.objects.filter(user=user, status__in=ACTIVE_STATUSES)
        .order_by("-created_at")
        .first()
    )


def get_case_by_thread(group_chat_id: int, message_thread_id: int) -> Case | None:
    """Find the case bound to a forum topic (group chat + thread id)."""
    return (
        Case.objects.filter(
            group_chat_id=group_chat_id,
            message_thread_id=message_thread_id,
        )
        .select_related("user")
        .first()
    )


def list_user_cases(user: TelegramUser, limit: int = 10) -> list[Case]:
    return list(Case.objects.filter(user=user).order_by("-created_at")[:limit])
