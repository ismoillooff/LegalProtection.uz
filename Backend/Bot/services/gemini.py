"""GeminiService — internal assistant for lawyers (TZ §12).

Gemini never replies to the user automatically. It only produces a
summary/category/draft that is posted into the topic as an internal note.
The whole thing degrades gracefully: if the API key is missing or the call
fails, callers get ``None`` and the bot keeps working.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass

from asgiref.sync import sync_to_async
from django.conf import settings

from .prompts import ANALYSIS_PROMPT, CATEGORIES

logger = logging.getLogger("bot.gemini")


@dataclass
class CaseAnalysis:
    summary: str
    category: str
    topic_name: str
    draft: str
    is_spam: bool
    raw: dict


def _is_enabled() -> bool:
    return bool(settings.GEMINI_API_KEY)


def _analyze_sync(text: str) -> CaseAnalysis | None:
    if not _is_enabled():
        return None
    try:
        from google import genai

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        prompt = ANALYSIS_PROMPT.format(text=text, categories=", ".join(CATEGORIES))
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        data = json.loads(response.text)
    except Exception:
        logger.exception("Gemini request failed")
        return None

    category = data.get("category", "other")
    if category not in CATEGORIES:
        category = "other"
    return CaseAnalysis(
        summary=data.get("summary", "").strip(),
        category=category,
        topic_name=data.get("topic_name", "").strip(),
        draft=data.get("draft", "").strip(),
        is_spam=bool(data.get("is_spam", False)),
        raw=data,
    )


async def analyze_case(text: str) -> CaseAnalysis | None:
    """Summarize + classify + draft in a single call. Returns ``None`` on failure."""
    if not text:
        return None
    return await sync_to_async(_analyze_sync, thread_sensitive=False)(text)


def format_internal_note(analysis: CaseAnalysis) -> str:
    """Render the analysis as the internal topic note (TZ §12)."""
    return (
        "🤖 <b>AI Summary:</b>\n"
        f"{analysis.summary or '—'}\n\n"
        f"<b>Kategoriya:</b>\n{analysis.category}\n\n"
        f"<b>Advokat uchun draft:</b>\n{analysis.draft or '—'}\n\n"
        "<i>Eslatma: Bu javob userga avtomatik yuborilmagan. "
        "Yuborishdan oldin advokat tekshirishi shart.</i>"
    )
