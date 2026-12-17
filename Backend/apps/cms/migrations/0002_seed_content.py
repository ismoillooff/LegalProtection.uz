from datetime import date

from django.db import migrations


SERVICES = [
    ("jinoyat", "Gavel", "Jinoyat ishlari", "Jinoyat ishlari bo'yicha himoya, sud jarayonida vakillik va apellyatsiya.", ["Tergov bosqichida himoya va guvoh sifatida ishtirok", "Sudgacha bo'lgan murosa va kelishuv strategiyasi", "Apellyatsiya va kassatsiya shikoyatlari", "Iqtisodiy va korruptsion ayblovlar bo'yicha himoya"]),
    ("korporativ", "Building2", "Korporativ huquq", "Kompaniyalarni ro'yxatdan o'tkazish, shartnomalar, M&A va biznes konsultatsiya.", ["MChJ, AJ va boshqa shakllarda ro'yxatdan o'tkazish", "Aktsioner kelishuvlari va due diligence", "Birlashish va qo'shilish (M&A) jarayonlari", "Korporativ nizolar va arbitraj"]),
    ("oilaviy", "Users", "Oilaviy nizolar", "Ajrim, alimentlar, bolalar tarbiyasi va meros bo'yicha xizmatlar.", ["Ajrim va mol-mulkni bo'lib berish", "Alimentlar undirish va bekor qilish", "Bola tarbiyasi va vasiylik masalalari", "Meros va vasiyatnoma rasmiylashtirish"]),
    ("mehnat", "Briefcase", "Mehnat huquqi", "Ishdan bo'shatish, mehnat shartnomalari va xodim/ish beruvchi nizolari.", ["Noqonuniy ishdan bo'shatishni e'tirof etish", "Mehnat shartnomalari va lokal hujjatlar tahlili", "Mehnat haqi va kompensatsiyalarni undirish", "Mehnat inspektsiyasi va sud jarayonlari"]),
    ("kochmas", "Home", "Ko‘chmas mulk", "Sotib olish-sotish, ijara, mulk huquqlari va er munosabatlari bo'yicha.", ["Sotib olish-sotish bitimlarini tayyorlash", "Ipoteka va kredit bilan bog'liq masalalar", "Yer uchastkasi huquqlari va qurilish", "Mulk nizolari va sud jarayonlari"]),
    ("shartnoma", "FileSignature", "Shartnomalar", "Shartnomalarni tuzish, ekspertizadan o'tkazish va tahlil qilish.", ["Tijorat va xizmat ko'rsatish shartnomalari", "Litsenziya, NDA va frenchayzing kelishuvlari", "Xalqaro shartnomalar va Incoterms tahlili", "Shartnoma buzilishi bo'yicha sud ishlari"]),
]

CASES = [
    ("Korporativ nizoda 4.2 mlrd so'mlik yechim", "Korporativ", "Yirik holding tarkibidagi kompaniya o'rtasidagi nizo natijasida mijoz aktivlari muzlatilgan edi.", "Sud oldidan murosa strategiyasi va paralel ravishda apellyatsiya tayyorlandi.", "Mijoz foydasiga 4.2 mlrd so'mlik yechim qabul qilindi va aktivlar qaytarildi.", date(2024, 9, 12), "8 oy"),
    ("Oilaviy nizoda bolaning manfaatlari himoyasi", "Oilaviy", "Ota-onaning ajralishi jarayonida bola tarbiyasi va alimentlar masalasi nizoga aylandi.", "Mediatsiya va sud orqali bolaning manfaatlarini birinchi o'ringa qo'yish.", "Mijoz uchun bolani tarbiyalash huquqi va adolatli alimentlar ta'minlandi.", date(2024, 7, 3), "5 oy"),
    ("Jinoyat ishida himoya — to'liq oqlash", "Jinoyat", "Mijozga nisbatan asossiz ayblov qo'yilgan, dalillar zaif tayyorlangan.", "Ekspertlar jalb etildi va prokuratura dalillaridagi tafovutlar fosh etildi.", "Sud mijozni to'liq oqladi, jinoiy ish yopildi.", date(2024, 5, 21), "11 oy"),
    ("Mehnat nizosi — kompensatsiya undirildi", "Mehnat", "Mijoz noqonuniy ravishda ishdan bo'shatilib, tovon olmagan edi.", "Mehnat inspektsiyasi va sudga murojaat orqali huquqlar tiklandi.", "Mijozga 12 oylik o'rtacha ish haqi miqdorida kompensatsiya to'landi.", date(2024, 3, 8), "4 oy"),
    ("Ko'chmas mulk: noto'g'ri rasmiylashtirilgan bitim", "Ko'chmas mulk", "Mijoz sotib olgan kvartira yuzasidan uchinchi shaxs da'vo qo'zg'atdi.", "Hujjatlar zanjiri tahlili va davlat reestriga tuzatish kiritish bo'yicha murojaat.", "Mulk huquqi to'liq tiklandi, da'vo rad etildi.", date(2024, 11, 14), "6 oy"),
    ("Xalqaro shartnoma bo'yicha arbitraj", "Korporativ", "Xorijiy hamkor shartnoma majburiyatlarini buzdi, mijoz katta zarar ko'rdi.", "ICC arbitraj sudida da'vo va xalqaro huquq normalari asosida himoya.", "Arbitraj mijoz foydasiga $850 000 kompensatsiya undirdi.", date(2025, 1, 30), "10 oy"),
]

PRICING = [
    ("Konsultatsiya", "Bepul", "30 daqiqa", "Ishingizni tushunish va dastlabki yo‘nalish berish.", ["30 daqiqalik uchrashuv", "Telegram orqali ham mavjud", "Yo‘nalish bo‘yicha tavsiya", "Hujjatlarning umumiy tahlili"], False),
    ("Standart paket", "2 500 000", "so‘m / oy", "Doimiy yuridik qo‘llab-quvvatlash kichik biznes uchun.", ["Oyiga 5 ta konsultatsiya", "Shartnomalarni tahlil qilish", "Hujjatlarni tayyorlash", "Email/telegram orqali javob 24 soat", "Sud oldidan vakillik (1 ish)"], True),
    ("Premium", "Kelishilgan", "individual", "Yirik biznes va murakkab ishlar uchun to‘liq xizmat.", ["Cheksiz konsultatsiya", "Sudda to‘liq vakillik", "Maxsus advokat biriktirish", "Bosqichli to‘lov tizimi", "Maxfiylik shartnomasi (NDA)", "24/7 favqulodda aloqa"], False),
]

VIDEOS = [
    ("qap5VRYkXSE", "Yangi tadbirkor uchun 5 ta huquqiy maslahat", "Korporativ", "8:42", "Biznes ochishdan oldin bilishingiz kerak bo‘lgan eng muhim huquqiy nuanslar."),
    ("9bZkp7q19f0", "Mehnat shartnomasi — nimaga e'tibor berish kerak?", "Mehnat", "12:15", "Ish boshlashdan oldin shartnomada qanday bandlarni tekshirish lozim."),
    ("kJQP7kiw5Fk", "Ajrim jarayoni: hujjatlardan sudgacha", "Oilaviy", "15:30", "Bola, mol-mulk va alimentlar masalasi qanday hal qilinadi."),
    ("M7lc1UVf-VE", "Ko‘chmas mulk sotib olishda 7 xato", "Ko‘chmas mulk", "10:08", "Uy yoki yer sotib olganda yo‘l qo‘yiladigan eng katta xatolar."),
    ("dQw4w9WgXcQ", "Merosni qanday rasmiylashtirish kerak?", "Meros", "9:24", "Notarius, sud va meros guvohnomasi — qadamma-qadam yo‘riqnoma."),
    ("L_jWHffIx5E", "Jinoyat ishida advokat roli", "Jinoyat", "14:50", "Advokat qachon va qanday himoya qilishi mumkinligini tushuntiramiz."),
]

CONSULTATIONS = [
    ("Online (Zoom/Telegram)", "Istalgan joydan video orqali — 30 daqiqa", "Bepul"),
    ("Ofisda yuzma-yuz", "Toshkent markaziy ofisida — 30 daqiqa", "Bepul"),
    ("Yozma yuridik xulosa", "Hujjatlarni tahlil + 5-7 sahifa xulosa", "Kelishilgan"),
    ("Express telefon", "10 daqiqalik tezkor maslahat", "Bepul"),
]


def seed(apps, schema_editor):
    SiteSettings = apps.get_model("cms", "SiteSettings")
    Service = apps.get_model("cms", "Service")
    CaseStudy = apps.get_model("cms", "CaseStudy")
    PricingPlan = apps.get_model("cms", "PricingPlan")
    Video = apps.get_model("cms", "Video")
    ConsultationType = apps.get_model("cms", "ConsultationType")

    SiteSettings.objects.get_or_create(pk=1)
    for order, (slug, icon, name, short, details) in enumerate(SERVICES):
        Service.objects.get_or_create(slug=slug, defaults={"icon": icon, "name": name, "short": short, "details": details, "sort_order": order})
    for order, (title, category, problem, solution, result, case_date, duration) in enumerate(CASES):
        CaseStudy.objects.get_or_create(title=title, defaults={"category": category, "problem": problem, "solution": solution, "result": result, "case_date": case_date, "duration": duration, "sort_order": order})
    for order, (name, price, suffix, description, features, highlight) in enumerate(PRICING):
        PricingPlan.objects.get_or_create(name=name, defaults={"price": price, "suffix": suffix, "description": description, "features": features, "highlight": highlight, "sort_order": order})
    for order, (youtube_id, title, category, duration, description) in enumerate(VIDEOS):
        Video.objects.get_or_create(youtube_id=youtube_id, defaults={"title": title, "category": category, "duration": duration, "description": description, "sort_order": order})
    for order, (title, description, price) in enumerate(CONSULTATIONS):
        ConsultationType.objects.get_or_create(title=title, defaults={"description": description, "price": price, "sort_order": order})


class Migration(migrations.Migration):
    dependencies = [("cms", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
