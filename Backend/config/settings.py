"""Django settings for the Advokatlik Byurosi Telegram bot project."""
from __future__ import annotations

import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env from the Backend/ directory if present.
load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: str = "") -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-insecure-secret-key")
DEBUG = env_bool("DEBUG", True)
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")

# Trust the webhook host for CSRF when it is configured behind HTTPS.
CSRF_TRUSTED_ORIGINS = env_list(
    "CSRF_TRUSTED_ORIGINS",
    "https://legalprotection.uz,https://www.legalprotection.uz,https://api.legalprotection.uz",
)
webhook_origin = os.getenv("TELEGRAM_WEBHOOK_URL", "").rsplit("/telegram", 1)[0]
if webhook_origin.startswith("https://") and webhook_origin not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append(webhook_origin)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Local apps
    "apps.users",
    "apps.cases",
    "apps.payments",
    "apps.cms",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
_database_url = os.getenv("DATABASE_URL", "").strip()
if _database_url:
    DATABASES = {
        # conn_health_checks lets close_old_connections() ping and drop a
        # silently-dropped connection (e.g. PostgreSQL idle timeout) instead of
        # handing back a dead handle. Essential for the long-lived bot process,
        # which recycles connections via DjangoConnectionMiddleware rather than
        # the HTTP request cycle.
        "default": dj_database_url.parse(
            _database_url, conn_max_age=600, conn_health_checks=True
        ),
    }
else:
    # SQLite fallback so the project runs out of the box for local dev/tests.
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# ---------------------------------------------------------------------------
# Auth / i18n / static
# ---------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

# ---------------------------------------------------------------------------
# Project / bot configuration
# ---------------------------------------------------------------------------
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_GROUP_CHAT_ID = int(os.getenv("TELEGRAM_GROUP_CHAT_ID") or 0)
TELEGRAM_WEBHOOK_URL = os.getenv("TELEGRAM_WEBHOOK_URL", "")
TELEGRAM_WEBHOOK_SECRET = os.getenv("TELEGRAM_WEBHOOK_SECRET", "")
# Lawyer/admin telegram id(s). Comma-separated list supported.
TELEGRAM_ADMIN_IDS = [int(x) for x in env_list("TELEGRAM_ADMIN_ID") if x.lstrip("-").isdigit()]

USE_CONTACT_REQUEST = env_bool("USE_CONTACT_REQUEST", True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

# Payment providers
CLICK_SERVICE_ID = os.getenv("CLICK_SERVICE_ID", "")
CLICK_MERCHANT_ID = os.getenv("CLICK_MERCHANT_ID", "")
CLICK_MERCHANT_USER_ID = os.getenv("CLICK_MERCHANT_USER_ID", "")
# Where Click returns the user after payment (return_url param). Bot deep link.
CLICK_RETURN_URL = os.getenv("CLICK_RETURN_URL", "")
CLICK_SECRET_KEY = os.getenv("CLICK_SECRET_KEY", "")
PAYME_MERCHANT_ID = os.getenv("PAYME_MERCHANT_ID", "")
# When set, build_url returns the payme.uz fallback link (opens the mobile app)
# instead of the checkout.paycom.uz web page. Often equal to the merchant id.
PAYME_FALLBACK_ID = os.getenv("PAYME_FALLBACK_ID", "")
# Where Payme returns the user after payment (c= param). Bot deep link.
PAYME_RETURN_URL = os.getenv("PAYME_RETURN_URL", "")
PAYME_SECRET_KEY = os.getenv("PAYME_SECRET_KEY", "")
PAYME_TEST_KEY = os.getenv("PAYME_TEST_KEY", "")
PAYME_EXTRA_AUTH_KEYS = env_list("PAYME_EXTRA_AUTH_KEYS")
# This must match the account field configured in the Payme merchant cabinet.
PAYME_ACCOUNT_FIELD = os.getenv("PAYME_ACCOUNT_FIELD", "telegram_user_id")
# Test mode -> checkout.test.paycom.uz; otherwise production checkout.paycom.uz.
PAYME_TEST_MODE = env_bool("PAYME_TEST_MODE", False)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{asctime} [{levelname}] {name}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "bot": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "aiogram": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}
