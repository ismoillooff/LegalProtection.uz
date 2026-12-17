# LegalProtection.uz — yangi server (2026-09-18)

Asosiy deploy hujjatiga nisbatan farqlar. Qolgan hamma narsa (to'lovlar tarixi, tuzoqlar) o'zgarmagan.

| | Eski server | Yangi server |
|---|---|---|
| IP | 188.245.121.141 (Hetzner) | 132.243.242.210 |
| Backend (gunicorn) | 127.0.0.1:8031 | **127.0.0.1:8004** |
| Frontend (node SSR) | 127.0.0.1:3081 | **127.0.0.1:8005** |
| PostgreSQL | 16 | 18 |
| Python | 3.12 | 3.14 (venv `Backend/.venv` qayta qurilgan) |

- Portlar server qonuni bo'yicha ketma-ket berildi (`/root/.claude/CLAUDE.md` ro'yxati).
  Koddagi default'lar (`Front/src/utils/{cms,forms}.functions.ts`), nginx konflari va systemd unitlari yangilandi;
  `/etc/legalprotection/frontend.env` da `CMS_API_URL` / `CMS_LEADS_API_URL` ham 8004 ga qaraydi.
- **Baza 2026-07-17 dumpidan tiklandi** (`backups/pre-texts-finance-20260717T002459Z.dump`) — eski serverdagi
  `stop-20260918` dumpi mavjud emas edi. 17-iyuldan keyingi foydalanuvchilar/murojaatlar/to'lovlar yo'q.
  Keyin 3 ta migratsiya qo'llandi (`cms.0006`, `cms.0007`, `payments.0005`); oldidan dump: `backups/pre-migrate-newserver-*.dump`.
- `deploy/systemd/` ga backend, bot, click-reconcile (service+timer) unitlari qayta yozildi; `deploy/nginx/` ga
  `click.legalprotection.uz.conf` qo'shildi. `api.` 80-portda `/payments/click/` redirect qilinmaydi.
  Xom IP uchun `server_name` bloki **qo'yilmadi** (umumiy catch-all boshqa loyihalarniki) — Click kabinetida domen URL ishlatilsin.
- SSL: Let's Encrypt `certonly --webroot -w /var/www/html` (3 sertifikat, 2026-12-17 gacha).
- Zipdagi eski artefaktlar saqlangan: `Backend/.venv.oldserver`, `Front/dist.oldserver` — kerak bo'lmasa o'chirish mumkin.
- Click: yangi IP `132.243.242.210` ni Click whitelist'iga qo'shdirish kerak bo'lishi mumkin (asosiy hujjat §8).
