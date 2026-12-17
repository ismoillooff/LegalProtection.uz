from __future__ import annotations

from django.db import models

from apps.users.models import TelegramUser


class CaseStatus(models.TextChoices):
    NEW = "new", "New"
    IN_PROGRESS = "in_progress", "In progress"
    WAITING_PAYMENT = "waiting_payment", "Waiting payment"
    ANSWERED = "answered", "Answered"
    CLOSED = "closed", "Closed"
    CANCELLED = "cancelled", "Cancelled"


class CaseCategory(models.TextChoices):
    FAMILY = "family", "Family"
    LABOR = "labor", "Labor"
    CRIMINAL = "criminal", "Criminal"
    CIVIL = "civil", "Civil"
    BUSINESS = "business", "Business"
    TAX = "tax", "Tax"
    ADMINISTRATIVE = "administrative", "Administrative"
    INHERITANCE = "inheritance", "Inheritance"
    REAL_ESTATE = "real_estate", "Real estate"
    OTHER = "other", "Other"


# Statuses for which the case still accepts new user messages into its topic.
ACTIVE_STATUSES = (CaseStatus.NEW, CaseStatus.IN_PROGRESS, CaseStatus.WAITING_PAYMENT, CaseStatus.ANSWERED)


class Case(models.Model):
    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE, related_name="cases")
    status = models.CharField(max_length=20, choices=CaseStatus.choices, default=CaseStatus.NEW)
    category = models.CharField(max_length=20, choices=CaseCategory.choices, null=True, blank=True)
    topic_name = models.CharField(max_length=255)
    group_chat_id = models.BigIntegerField()
    message_thread_id = models.BigIntegerField(db_index=True)
    first_message_text = models.TextField(null=True, blank=True)
    gemini_summary = models.TextField(null=True, blank=True)
    gemini_category_raw = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Case"
        verbose_name_plural = "Cases"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["group_chat_id", "message_thread_id"]),
            models.Index(fields=["user", "status"]),
        ]

    def __str__(self) -> str:
        return f"Case #{self.pk} ({self.get_status_display()})"

    @property
    def is_active(self) -> bool:
        return self.status in ACTIVE_STATUSES


class CaseMessage(models.Model):
    class SenderType(models.TextChoices):
        USER = "user", "User"
        LAWYER = "lawyer", "Lawyer"
        BOT = "bot", "Bot"
        AI = "ai", "AI"
        SYSTEM = "system", "System"

    class MessageType(models.TextChoices):
        TEXT = "text", "Text"
        PHOTO = "photo", "Photo"
        DOCUMENT = "document", "Document"
        VOICE = "voice", "Voice"
        VIDEO = "video", "Video"
        AUDIO = "audio", "Audio"
        UNKNOWN = "unknown", "Unknown"

    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="messages")
    sender_type = models.CharField(max_length=10, choices=SenderType.choices)
    telegram_chat_id = models.BigIntegerField()
    telegram_user_id = models.BigIntegerField(null=True, blank=True)
    telegram_message_id = models.BigIntegerField()
    message_thread_id = models.BigIntegerField(null=True, blank=True)
    message_type = models.CharField(max_length=10, choices=MessageType.choices, default=MessageType.TEXT)
    text = models.TextField(null=True, blank=True)
    file_id = models.TextField(null=True, blank=True)
    caption = models.TextField(null=True, blank=True)
    raw_update = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Case message"
        verbose_name_plural = "Case messages"
        ordering = ("created_at",)

    def __str__(self) -> str:
        return f"{self.get_sender_type_display()} message on case #{self.case_id}"
