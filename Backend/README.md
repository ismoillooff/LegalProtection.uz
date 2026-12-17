# Advokatlik Byurosi — Telegram Bot (Django + aiogram 3)

Telegram bot for a law firm. Clients send legal requests to the bot; each request
becomes a **forum topic** in a private lawyers' supergroup. Lawyer replies typed in
that topic are delivered back to the exact client. Gemini is used only as an
**internal** assistant (summary / category / draft) — it never answers the client
automatically.

Full specification: [`docs/telegram-bot-tz.md`](../docs/telegram-bot-tz.md).

## Stack

- Python 3.11+ / Django 5
- aiogram 3
- PostgreSQL (SQLite fallback for local dev) + Redis
- Google Gemini (optional; degrades gracefully if unset)

## Project layout

```
Backend/
  config/            # Django settings, urls, wsgi/asgi
  apps/
    users/           # TelegramUser model, services, runbot/webhook commands
    cases/           # Case + CaseMessage models, services, selectors
    payments/        # Payment model, services, Click/Payme webhooks
  Bot/               # aiogram bot (handlers, keyboards, middlewares, services)
    handlers/        # start, menu, cases, group, admin_commands
    keyboards/       # inline.py, reply.py
    services/        # routing, gemini, case_flow, message_utils
    webhook.py       # Django async webhook view
    loader.py        # bot/dispatcher singletons + django.setup()
```

## Setup

```bash
cd Backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then fill in the values
python manage.py migrate
python manage.py createsuperuser
```

### Required environment

| Variable | Purpose |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Bot token from @BotFather |
| `TELEGRAM_GROUP_CHAT_ID` | Lawyers' supergroup id (negative, e.g. `-1001234567890`) |
| `TELEGRAM_WEBHOOK_URL` / `TELEGRAM_WEBHOOK_SECRET` | Production webhook only |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | Optional AI assist |
| `DATABASE_URL` / `REDIS_URL` | Leave `DATABASE_URL` empty to use SQLite |
| `PAYME_MERCHANT_ID` / `PAYME_SECRET_KEY` / `PAYME_TEST_KEY` | Payme merchant cabinet values; sandbox uses `TEST_KEY` |
| `PAYME_EXTRA_AUTH_KEYS` | Optional comma-separated fallback auth keys |
| `PAYME_ACCOUNT_FIELD` | Payme account field name, defaults to `telegram_user_id` |
| `PAYME_TEST_MODE` | `True` for `checkout.test.paycom.uz`, `False` for production |
| `CLICK_SERVICE_ID` / `CLICK_MERCHANT_ID` / `CLICK_MERCHANT_USER_ID` / `CLICK_SECRET_KEY` | Click merchant values |

### Telegram group requirements (TZ §7)

- Supergroup with **Topics/Forum enabled**.
- Bot added and made **admin** with the **Manage Topics** (`can_manage_topics`) right.
- Put the group's chat id in `TELEGRAM_GROUP_CHAT_ID`.

## Running

**Local development (long polling):**

```bash
python manage.py runbot
```

**Production (webhook):**

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:8000   # serves POST /telegram/webhook/
python manage.py setwebhook                            # register the webhook
# python manage.py deletewebhook                       # switch back to polling
```

The webhook view validates the `X-Telegram-Bot-Api-Secret-Token` header against
`TELEGRAM_WEBHOOK_SECRET`.

**Docker:**

```bash
docker compose up --build      # db + redis + web (gunicorn) + bot
```

## Tests

```bash
python manage.py test
```

Covers user creation, phone validation, active-case lookup, case creation,
thread→case routing, lawyer→user delivery, ignoring the bot's own messages,
keeping admin commands / `#internal` notes out of the user chat, and callback data.

## Lawyer / admin commands (inside a case topic only)

| Command | Effect |
|---|---|
| `/close` | Close the case and notify the client |
| `/status <new\|in_progress\|waiting_payment\|answered\|closed\|cancelled>` | Change status |
| `/summary` | (Re)generate the Gemini internal note |
| `/price <amount>` | Create a pending payment and set status to `waiting_payment` |
| `/user` | Show the client's internal info |

Add `#internal` to any reply to keep it in the group and out of the client chat.

## Admin

`/admin/` exposes Telegram users, cases (with inline messages), and payments.

## Payments

Payme merchant endpoint:

```text
POST https://your-domain.example/payments/payme/
```

Payme merchant cabinet method list:

```text
CheckPerformTransaction
CreateTransaction
PerformTransaction
CancelTransaction
CheckTransaction
GetStatement
SetFiscalData
```

The checkout link sends `ac.<PAYME_ACCOUNT_FIELD>` with the Telegram user id.
Keep the Payme cabinet account field equal to `PAYME_ACCOUNT_FIELD`; the default
is `telegram_user_id`.
For sandbox testing, put the Payme cabinet `TEST_KEY` into `PAYME_TEST_KEY`;
otherwise sandbox requests return `-32504` before amount/account checks run.

Click callback endpoints:

```text
POST https://your-domain.example/payments/click/prepare/
POST https://your-domain.example/payments/click/complete/
```

If the domain is proxied through Cloudflare and Click receives "supplier did not
respond", use the direct origin callback URLs in the Click cabinet instead:

```text
POST https://click.legalprotection.uz/payments/click/prepare/
POST https://click.legalprotection.uz/payments/click/complete/
```

The Click payment attribute is `telegram_id`. Payment links send
`transaction_param=<telegram_id>`, and the `merchant_prepare_id` returned from
Prepare is the internal `Payment` ID used again during Complete. Legacy links
that sent the internal payment ID as `transaction_param` are still accepted.
