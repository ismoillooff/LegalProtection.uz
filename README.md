<div align="center">

# LEGAL PROTECTION

### Advokatlik byurosi sayti · Murojaatlar · Telegram bot · To‘lovlar

**Django backend va TanStack Start frontenddan iborat to‘liq loyiha**

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-production-4169E1?logo=postgresql&logoColor=white)
![Telegram](https://img.shields.io/badge/aiogram-3-26A5E4?logo=telegram&logoColor=white)

[Sayt](https://legalprotection.uz) · [Bot](https://t.me/LegalsUzBot) · [Dasturchi](https://t.me/ismoillooff)

</div>

---

## 📖 Loyiha haqida

LegalProtection advokatlik byurosining ommaviy sayti, kontent boshqaruvi va Telegram orqali murojaat qabul qilish tizimini birlashtiradi. Mijoz yuborgan murojaat advokatlar superguruhida alohida forum mavzusiga aylanadi; advokatning javobi tegishli mijozga qaytariladi.

AI yordamchisi murojaatni qisqartirish, tasniflash va javob loyihasi uchun ichki vosita sifatida ishlatiladi. U mijozga mustaqil ravishda yuridik javob beradigan avtomatik xizmat sifatida talqin qilinmaydi.

## 🧭 Mundarija

- [Imkoniyatlar](#-imkoniyatlar)
- [Tuzilma va arxitektura](#-tuzilma-va-arxitektura)
- [Lokal o‘rnatish](#-lokal-ornatish)
- [Telegram sozlash](#-telegram-sozlash)
- [Muhit](#️-muhit)
- [Production](#-production)
- [Tekshiruv](#-tekshiruv)
- [Aloqa](#-dasturchi-va-foydalanish)

## ✨ Imkoniyatlar

| Modul | Vazifa |
|---|---|
| Sayt | Xizmatlar va byuro kontentini ko‘rsatish |
| CMS | Sayt ma’lumotlarini Django orqali boshqarish |
| Murojaat | Mijoz, ish va xabarlar o‘rtasidagi bog‘lanish |
| Advokat guruhi | Har bir ish uchun Topics/Forum mavzusi |
| Bot | Ro‘yxatdan o‘tish, murojaat va javoblarni uzatish |
| To‘lov | Payme/Click integratsiyasi va to‘lov modellari |
| AI | Advokat uchun ichki qisqa xulosa, kategoriya va draft |

Mijoz yozishmalari, to‘lovlar, telefon raqamlari va production bazasi repoga kiritilmagan.

## 📁 Tuzilma va arxitektura

```text
Front/                   React + TypeScript + TanStack Start / Nitro
Backend/
  config/                Django sozlamalari va marshrutlar
  apps/users/            Telegram foydalanuvchilari
  apps/cases/            Ishlar va xabarlar
  apps/payments/         To‘lovlar va callbacklar
  apps/cms/              Sayt kontenti
  Bot/                   aiogram handlerlari va xizmatlari
deploy/                  Nginx va systemd shablonlari
```

```text
Sayt ──HTTPS──> Nginx ──> Nitro frontend
                    └──> Django API ──> PostgreSQL
Telegram mijoz <──> Bot <──> Advokatlar forum guruhi
Provayder ──callback──> Django to‘lov marshrutlari
```

## 🚀 Lokal o‘rnatish

Python 3.12+, Node.js 22 va npm kerak. Production PostgreSQL ishlatadi; lokal konfiguratsiyada SQLite fallback bor.

```bash
git clone https://github.com/ismoillooff/LegalProtection.uz.git
cd LegalProtection.uz/Backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# DJANGO_SECRET_KEY, hostlar va lokal DB sozlamalarini kiriting
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8104
```

Frontend alohida terminalda:

```bash
cd LegalProtection.uz/Front
npm ci
npm run dev
```

Frontenddagi API/Supabase integratsiyasi sozlamalarini o‘zingizning muhitga moslang. Ommaviy frontend kalitlari backend maxfiy kalitlari o‘rnini bosa olmaydi.

## 🤖 Telegram sozlash

1. BotFather’dan o‘zingizga tegishli bot tokenini oling.
2. Advokatlar superguruhida Topics/Forum’ni yoqing.
3. Botga mavzularni boshqarish (`can_manage_topics`) huquqini bering.
4. Token va guruh identifikatorini backend `.env` fayliga yozing.
5. Bitta qabul qilish rejimini tanlang: long polling yoki webhook.

```bash
cd Backend
python manage.py runbot
```

| Buyruq | Vazifa |
|---|---|
| `/close` | Ishni yopish va mijozni xabardor qilish |
| `/status` | Ish holatini o‘zgartirish |
| `/summary` | Ichki AI xulosasi |
| `/price` | Kutilayotgan to‘lovni yaratish |
| `/user` | Ishga bog‘langan foydalanuvchi haqida ma’lumot |

`#internal` bilan belgilangan advokat qaydi mijozga uzatilmaydi. Batafsil oqim: [Backend README](Backend/README.md).

## ⚙️ Muhit

| O‘zgaruvchi | Vazifa |
|---|---|
| `DJANGO_SECRET_KEY` | Yangi Django kaliti |
| `DATABASE_URL` | PostgreSQL yoki lokal baza |
| `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` | Host va HTTPS ruxsatlari |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_GROUP_CHAT_ID` | Bot va advokatlar guruhi |
| `TELEGRAM_WEBHOOK_URL`, `TELEGRAM_WEBHOOK_SECRET` | Faqat webhook rejimi |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | Ixtiyoriy ichki AI |
| `PAYME_*`, `CLICK_*` | Merchant sozlamalari; haqiqiy qiymatlar Git’da emas |
| `REDIS_URL` | Redis talab qiladigan oqimlar uchun |

## 🌍 Production

Amaldagi ko‘chirilgan serverda backend `127.0.0.1:8104`, frontend `127.0.0.1:8105` da. Servislar `hostman-legalprotection-{backend,frontend,bot}` nomi bilan ishlaydi; bot long polling rejimida.

Frontendning tayyor server buildini Nginx ortida Node orqali ishga tushiring. `npm run build` chiqish katalogini `Front/vite.config.ts` va build natijasiga qarab tekshiring; production’da oddiy Vite dev server ishlatilmaydi.

| Domen | Vazifa |
|---|---|
| `legalprotection.uz` | Sayt |
| `api.legalprotection.uz` | Django API, admin va payment marshrutlari |
| `click.legalprotection.uz` | Cheklangan Click callback endpointlari |

Payme marshruti `/payments/payme/`; Click uchun `/payments/click/prepare/` va `/payments/click/complete/`. Yangi merchant kabinetida callback domenlarini tekshiring. `/` ildizining 404 qaytarishi callback o‘chiq degani emas.

## 🧪 Tekshiruv

```bash
cd Backend
python manage.py check
python manage.py test
cd ../Front
npm run lint
npm run build
```

Avval alohida bot, test guruh va provayder sandboxidan foydalaning. Production mijoz ishlarini test fixture sifatida ko‘chirmang.

## 🤝 Dasturchi va foydalanish

**Hayotbek Ismoilov — Ismoillooff** · [Portfolio](https://ismoillooff.uz/uz) · [Telegram](https://t.me/ismoillooff) · [GitHub](https://github.com/ismoillooff) · [Instagram](https://instagram.com/ismoillooff)

Kod, dizayn va brenddan qayta foydalanish shartlarini loyiha egasi yoki muallif bilan kelishing. Reponing public holati mijoz yozishmalari yoki boshqa yopiq materiallarga huquq bermaydi.
