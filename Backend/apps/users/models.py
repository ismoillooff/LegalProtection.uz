from __future__ import annotations

from django.db import models


class TelegramUser(models.Model):
    """A person interacting with the bot via Telegram."""

    telegram_id = models.BigIntegerField(unique=True, db_index=True)
    username = models.CharField(max_length=64, null=True, blank=True)
    first_name = models.CharField(max_length=128, null=True, blank=True)
    last_name = models.CharField(max_length=128, null=True, blank=True)
    phone_number = models.CharField(max_length=32, null=True, blank=True)
    language_code = models.CharField(max_length=8, null=True, blank=True)
    balance = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    is_phone_verified = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)
    is_vip = models.BooleanField(default=False)
    private_is_admin = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_seen_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Telegram user"
        verbose_name_plural = "Telegram users"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return self.display_name

    @property
    def display_name(self) -> str:
        full_name = " ".join(part for part in (self.first_name, self.last_name) if part).strip()
        if full_name:
            return full_name
        if self.username:
            return f"@{self.username}"
        return f"User {self.telegram_id}"
