"""Helpers to classify aiogram messages and extract media (TZ §9)."""
from __future__ import annotations

from dataclasses import dataclass

from aiogram.types import Message

from apps.cases.models import CaseMessage

# Tokens stripped from lawyer replies before forwarding to the user (TZ §8.5).
INTERNAL_MARKER = "#internal"


@dataclass
class ExtractedMessage:
    message_type: str
    text: str | None = None
    caption: str | None = None
    file_id: str | None = None


def extract_message(message: Message) -> ExtractedMessage:
    """Map an aiogram :class:`Message` onto our normalized representation."""
    MT = CaseMessage.MessageType
    if message.photo:
        # photo is a list of sizes; the last is the highest resolution.
        return ExtractedMessage(MT.PHOTO, caption=message.caption, file_id=message.photo[-1].file_id)
    if message.document:
        return ExtractedMessage(MT.DOCUMENT, caption=message.caption, file_id=message.document.file_id)
    if message.voice:
        return ExtractedMessage(MT.VOICE, caption=message.caption, file_id=message.voice.file_id)
    if message.video:
        return ExtractedMessage(MT.VIDEO, caption=message.caption, file_id=message.video.file_id)
    if message.audio:
        return ExtractedMessage(MT.AUDIO, caption=message.caption, file_id=message.audio.file_id)
    if message.text:
        return ExtractedMessage(MT.TEXT, text=message.text)
    return ExtractedMessage(MT.UNKNOWN)


def is_internal_note(message: Message) -> bool:
    """True if a lawyer marked the message as internal (must not reach user)."""
    body = message.text or message.caption or ""
    return INTERNAL_MARKER in body.lower()


def is_command(message: Message) -> bool:
    body = (message.text or message.caption or "").lstrip()
    return body.startswith("/")
