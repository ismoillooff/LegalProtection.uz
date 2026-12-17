"""Lightweight fake aiogram objects for unit tests (no network)."""
from __future__ import annotations

from types import SimpleNamespace


def fake_message(
    *,
    text: str | None = "Salom",
    caption: str | None = None,
    chat_id: int = 123,
    chat_type: str = "private",
    message_id: int = 7,
    from_user_id: int | None = 123,
    is_bot: bool = False,
    message_thread_id: int | None = None,
) -> SimpleNamespace:
    from_user = (
        SimpleNamespace(id=from_user_id, is_bot=is_bot, username="u", first_name="F", last_name=None, language_code="uz")
        if from_user_id is not None
        else None
    )
    return SimpleNamespace(
        text=text,
        caption=caption,
        photo=None,
        document=None,
        voice=None,
        video=None,
        audio=None,
        chat=SimpleNamespace(id=chat_id, type=chat_type),
        from_user=from_user,
        message_id=message_id,
        message_thread_id=message_thread_id,
        model_dump=lambda **kwargs: {"message_id": message_id, "text": text},
    )
