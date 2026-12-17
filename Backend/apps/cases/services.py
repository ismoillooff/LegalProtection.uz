"""Case business logic (synchronous, ORM-facing)."""
from __future__ import annotations

from django.utils import timezone

from apps.users.models import TelegramUser

from .models import Case, CaseMessage, CaseStatus


def create_case_for_user(
    user: TelegramUser,
    *,
    topic_name: str,
    group_chat_id: int,
    message_thread_id: int,
    first_message_text: str | None = None,
    category: str | None = None,
) -> Case:
    """Create a new case already bound to its forum topic."""
    return Case.objects.create(
        user=user,
        topic_name=topic_name,
        group_chat_id=group_chat_id,
        message_thread_id=message_thread_id,
        first_message_text=first_message_text,
        category=category,
        status=CaseStatus.NEW,
    )


def set_case_status(case: Case, status: str) -> Case:
    case.status = status
    fields = ["status", "updated_at"]
    if status == CaseStatus.CLOSED and case.closed_at is None:
        case.closed_at = timezone.now()
        fields.append("closed_at")
    case.save(update_fields=fields)
    return case


def close_case(case: Case) -> Case:
    return set_case_status(case, CaseStatus.CLOSED)


def attach_topic(case: Case, group_chat_id: int, message_thread_id: int, topic_name: str) -> Case:
    case.group_chat_id = group_chat_id
    case.message_thread_id = message_thread_id
    case.topic_name = topic_name
    case.save(update_fields=["group_chat_id", "message_thread_id", "topic_name", "updated_at"])
    return case


def update_topic_name(case: Case, topic_name: str) -> Case:
    case.topic_name = topic_name
    case.save(update_fields=["topic_name", "updated_at"])
    return case


def set_summary(case: Case, summary: str, category_raw: dict | None = None, category: str | None = None) -> Case:
    case.gemini_summary = summary
    fields = ["gemini_summary", "updated_at"]
    if category_raw is not None:
        case.gemini_category_raw = category_raw
        fields.append("gemini_category_raw")
    if category:
        case.category = category
        fields.append("category")
    case.save(update_fields=fields)
    return case


def save_case_message(
    case: Case,
    *,
    sender_type: str,
    telegram_chat_id: int,
    telegram_message_id: int,
    message_type: str = CaseMessage.MessageType.TEXT,
    telegram_user_id: int | None = None,
    message_thread_id: int | None = None,
    text: str | None = None,
    file_id: str | None = None,
    caption: str | None = None,
    raw_update: dict | None = None,
) -> CaseMessage:
    return CaseMessage.objects.create(
        case=case,
        sender_type=sender_type,
        telegram_chat_id=telegram_chat_id,
        telegram_user_id=telegram_user_id,
        telegram_message_id=telegram_message_id,
        message_thread_id=message_thread_id,
        message_type=message_type,
        text=text,
        file_id=file_id,
        caption=caption,
        raw_update=raw_update,
    )
