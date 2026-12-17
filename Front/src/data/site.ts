import {
  Gavel,
  Building2,
  Users,
  Briefcase,
  ShieldCheck,
  Scale,
  Home,
  FileSignature,
  Search,
  ClipboardCheck,
  Handshake,
  Trophy,
  BookOpen,
  GraduationCap,
  Award,
} from "lucide-react";

export const services = [
  {
    slug: "jinoyat",
    icon: Gavel,
    name: "Jinoyat ishlari",
    short: "Jinoyat ishlari bo'yicha himoya, sud jarayonida vakillik va apellyatsiya.",
    details: [
      "Tergov bosqichida himoya va guvoh sifatida ishtirok",
      "Sudgacha bo'lgan murosa va kelishuv strategiyasi",
      "Apellyatsiya va kassatsiya shikoyatlari",
      "Iqtisodiy va korruptsion ayblovlar bo'yicha himoya",
    ],
  },
  {
    slug: "korporativ",
    icon: Building2,
    name: "Korporativ huquq",
    short: "Kompaniyalarni ro'yxatdan o'tkazish, shartnomalar, M&A va biznes konsultatsiya.",
    details: [
      "MChJ, AJ va boshqa shakllarda ro'yxatdan o'tkazish",
      "Aktsioner kelishuvlari va due diligence",
      "Birlashish va qo'shilish (M&A) jarayonlari",
      "Korporativ nizolar va arbitraj",
    ],
  },
  {
    slug: "oilaviy",
    icon: Users,
    name: "Oilaviy nizolar",
    short: "Ajrim, alimentlar, bolalar tarbiyasi va meros bo'yicha xizmatlar.",
    details: [
      "Ajrim va mol-mulkni bo'lib berish",
      "Alimentlar undirish va bekor qilish",
      "Bola tarbiyasi va vasiylik masalalari",
      "Meros va vasiyatnoma rasmiylashtirish",
    ],
  },
  {
    slug: "mehnat",
    icon: Briefcase,
    name: "Mehnat huquqi",
    short: "Ishdan bo'shatish, mehnat shartnomalari va xodim/ish beruvchi nizolari.",
    details: [
      "Noqonuniy ishdan bo'shatishni e'tirof etish",
      "Mehnat shartnomalari va lokal hujjatlar tahlili",
      "Mehnat haqi va kompensatsiyalarni undirish",
      "Mehnat inspektsiyasi va sud jarayonlari",
    ],
  },
  {
    slug: "kochmas",
    icon: Home,
    name: "Ko‘chmas mulk",
    short: "Sotib olish-sotish, ijara, mulk huquqlari va er munosabatlari bo'yicha.",
    details: [
      "Sotib olish-sotish bitimlarini tayyorlash",
      "Ipoteka va kredit bilan bog'liq masalalar",
      "Yer uchastkasi huquqlari va qurilish",
      "Mulk nizolari va sud jarayonlari",
    ],
  },
  {
    slug: "shartnoma",
    icon: FileSignature,
    name: "Shartnomalar",
    short: "Shartnomalarni tuzish, ekspertizadan o'tkazish va tahlil qilish.",
    details: [
      "Tijorat va xizmat ko'rsatish shartnomalari",
      "Litsenziya, NDA va frenchayzing kelishuvlari",
      "Xalqaro shartnomalar va Incoterms tahlili",
      "Shartnoma buzilishi bo'yicha sud ishlari",
    ],
  },
];

export const stats = [
  { value: "15+", label: "Yillik tajriba" },
  { value: "1200+", label: "Yopilgan ish" },
  { value: "98%", label: "Mijoz mamnuniyati" },
  { value: "40+", label: "Ekspert advokat" },
];

export const cases = [
  {
    id: "case-1",
    title: "Korporativ nizoda 4.2 mlrd so'mlik yechim",
    category: "Korporativ",
    problem:
      "Yirik holding tarkibidagi kompaniya o'rtasidagi nizo natijasida mijoz aktivlari muzlatilgan edi.",
    solution: "Sud oldidan murosa strategiyasi va paralel ravishda apellyatsiya tayyorlandi.",
    result: "Mijoz foydasiga 4.2 mlrd so'mlik yechim qabul qilindi va aktivlar qaytarildi.",
    date: "2024-09-12",
    duration: "8 oy",
  },
  {
    id: "case-2",
    title: "Oilaviy nizoda bolaning manfaatlari himoyasi",
    category: "Oilaviy",
    problem:
      "Ota-onaning ajralishi jarayonida bola tarbiyasi va alimentlar masalasi nizoga aylandi.",
    solution: "Mediatsiya va sud orqali bolaning manfaatlarini birinchi o'ringa qo'yish.",
    result: "Mijoz uchun bolani tarbiyalash huquqi va adolatli alimentlar ta'minlandi.",
    date: "2024-07-03",
    duration: "5 oy",
  },
  {
    id: "case-3",
    title: "Jinoyat ishida himoya — to'liq oqlash",
    category: "Jinoyat",
    problem: "Mijozga nisbatan asossiz ayblov qo'yilgan, dalillar zaif tayyorlangan.",
    solution: "Ekspertlar jalb etildi va prokuratura dalillaridagi tafovutlar fosh etildi.",
    result: "Sud mijozni to'liq oqladi, jinoiy ish yopildi.",
    date: "2024-05-21",
    duration: "11 oy",
  },
  {
    id: "case-4",
    title: "Mehnat nizosi — kompensatsiya undirildi",
    category: "Mehnat",
    problem: "Mijoz noqonuniy ravishda ishdan bo'shatilib, tovon olmagan edi.",
    solution: "Mehnat inspektsiyasi va sudga murojaat orqali huquqlar tiklandi.",
    result: "Mijozga 12 oylik o'rtacha ish haqi miqdorida kompensatsiya to'landi.",
    date: "2024-03-08",
    duration: "4 oy",
  },
  {
    id: "case-5",
    title: "Ko'chmas mulk: notog'ri rasmiylashtirilgan bitim",
    category: "Ko'chmas mulk",
    problem: "Mijoz sotib olgan kvartira yuzasidan uchinchi shaxs da'vo qo'zg'atdi.",
    solution: "Hujjatlar zanjiri tahlili va davlat reestriga tuzatish kiritish bo'yicha murojaat.",
    result: "Mulk huquqi to'liq tiklandi, da'vo rad etildi.",
    date: "2024-11-14",
    duration: "6 oy",
  },
  {
    id: "case-6",
    title: "Xalqaro shartnoma bo'yicha arbitraj",
    category: "Korporativ",
    problem: "Xorijiy hamkor shartnoma majburiyatlarini buzdi, mijoz katta zarar ko'rdi.",
    solution: "ICC arbitraj sudida da'vo va xalqaro huquq normalari asosida himoya.",
    result: "Arbitraj mijoz foydasiga $850 000 kompensatsiya undirdi.",
    date: "2025-01-30",
    duration: "10 oy",
  },
];

export const blog = [
  {
    slug: "biznes-shartnoma",
    title: "Biznes shartnomalarni tuzishda eng ko‘p yo‘l qo‘yiladigan 7 xato",
    category: "Korporativ",
    excerpt:
      "Shartnomada bitta noaniq jumla millionlab yo‘qotishga olib kelishi mumkin. Mana eng katta xatolar.",
    date: "2025-01-12",
    read: "6 daqiqa",
    author: "Bekzod Karimov",
  },
  {
    slug: "merosni-tugri",
    title: "Merosni to‘g‘ri rasmiylashtirish — qadamma-qadam yo‘riqnoma",
    category: "Oilaviy",
    excerpt:
      "Notarius, sud va meros guvohnomasi — qaysi tartibda nima qilinadi? Amaliy yo'riqnoma.",
    date: "2024-12-22",
    read: "8 daqiqa",
    author: "Sevara Yusupova",
  },
  {
    slug: "ish-haqi",
    title: "Ishdan bo‘shatishdan keyingi huquqlaringiz",
    category: "Mehnat",
    excerpt:
      "Agar siz noqonuniy bo‘shatildingizmi? Qanday harakat qilish va qaysi muddatlarda murojaat etish kerak.",
    date: "2024-11-30",
    read: "5 daqiqa",
    author: "Diyora Ismailova",
  },
  {
    slug: "jinoyat-himoya",
    title: "Tergovda guvoh sifatida chaqirilsangiz: 5 muhim qoida",
    category: "Jinoyat",
    excerpt: "Advokatsiz tergovga bormang. Mana sizning huquqlaringiz va majburiy qadamlar.",
    date: "2024-10-18",
    read: "7 daqiqa",
    author: "Anvar Ergashev",
  },
  {
    slug: "kochmas-mulk-tekshiruv",
    title: "Uy sotib olishda hujjatlarni qanday tekshirish kerak?",
    category: "Ko‘chmas mulk",
    excerpt: "Kadastr, davlat reestri va sud arxivi — sotib olishdan oldin nima tekshiriladi?",
    date: "2024-09-05",
    read: "9 daqiqa",
    author: "Jasur Xolmatov",
  },
  {
    slug: "nda-shartnoma",
    title: "NDA shartnomasi: maxfiylikni qanday himoya qilish?",
    category: "Korporativ",
    excerpt: "Maxfiylik shartnomasining asosiy bandlari va Uzbekistondagi amaliyot.",
    date: "2024-08-21",
    read: "6 daqiqa",
    author: "Madina Tursunova",
  },
];

export const faq = [
  {
    q: "Birinchi konsultatsiya pulli yoki bepul?",
    a: "Telegram bot orqali dastlabki konsultatsiya bepul. Ofisda yuzma-yuz uchrashuv esa 30 daqiqa uchun bepul, undan keyin standart tarif amal qiladi.",
  },
  {
    q: "Maxfiylik kafolatlanadimi?",
    a: "Ha. Advokat va mijoz o'rtasidagi har qanday ma'lumot kasbiy maxfiylik bilan himoyalangan, hatto sud ham buni so'ray olmaydi.",
  },
  {
    q: "Ishni qabul qilishdan oldin uning natijasini bilamizmi?",
    a: 'Har bir ishni avval batafsil tahlil qilamiz va realistik prognoz beramiz. Biz hech qachon "100% yutamiz" deb va\'da bermaymiz.',
  },
  {
    q: "To'lov qanday amalga oshiriladi?",
    a: "Bosqichli to'lov, qat'iy narx yoki natijaga bog'liq haq — har bir holat uchun moslashuvchan tarif tizimi mavjud.",
  },
  {
    q: "Boshqa shahardan murojaat qilsam bo'ladimi?",
    a: "Albatta. Online konsultatsiya, hujjatlarni elektron tarzda qabul qilish va sudda vakillik xizmatlari mavjud.",
  },
  {
    q: "Ish qancha vaqt davom etadi?",
    a: "Bu ishning murakkabligiga bog'liq. Oddiy konsultatsiya — 1 kun, sud jarayonlari esa 3 oydan 1 yilgacha davom etishi mumkin. Har bir ish uchun aniq jadval beramiz.",
  },
  {
    q: "Agar ish yutilmasa, pul qaytariladimi?",
    a: "Ba'zi turdagi ishlar uchun \"natijaga bog'liq haq\" sxemasi mavjud — bunda asosiy to'lov faqat ish yutilganda olinadi. Bu shartlar shartnoma tuzilishidan oldin kelishiladi.",
  },
  {
    q: "Hujjatlarni qaerga olib kelishim kerak?",
    a: "Ofisimizga olib kelishingiz, kuryer orqali yuborishingiz yoki elektron skan-nusxalarni Telegram/email orqali yuborishingiz mumkin.",
  },
];

export const team = [
  {
    name: "Bekzod Karimov",
    role: "Bosh advokat",
    field: "Korporativ huquq, M&A",
    icon: Scale,
    experience: "18 yil",
    cases: "320+",
  },
  {
    name: "Sevara Yusupova",
    role: "Yetakchi advokat",
    field: "Oilaviy va meros huquqi",
    icon: Users,
    experience: "12 yil",
    cases: "240+",
  },
  {
    name: "Anvar Ergashev",
    role: "Senior advokat",
    field: "Jinoyat va sud jarayonlari",
    icon: Gavel,
    experience: "15 yil",
    cases: "410+",
  },
  {
    name: "Diyora Ismailova",
    role: "Advokat",
    field: "Mehnat va biznes huquqi",
    icon: Briefcase,
    experience: "9 yil",
    cases: "180+",
  },
  {
    name: "Jasur Xolmatov",
    role: "Advokat",
    field: "Ko‘chmas mulk va shartnomalar",
    icon: Home,
    experience: "11 yil",
    cases: "220+",
  },
  {
    name: "Madina Tursunova",
    role: "Yuridik maslahatchi",
    field: "Maxfiylik va GDPR",
    icon: ShieldCheck,
    experience: "7 yil",
    cases: "140+",
  },
];

export const pricing = [
  {
    name: "Konsultatsiya",
    price: "Bepul",
    suffix: "30 daqiqa",
    description: "Ishingizni tushunish va dastlabki yo‘nalish berish.",
    features: [
      "30 daqiqalik uchrashuv",
      "Telegram orqali ham mavjud",
      "Yo‘nalish bo‘yicha tavsiya",
      "Hujjatlarning umumiy tahlili",
    ],
    highlight: false,
  },
  {
    name: "Standart paket",
    price: "2 500 000",
    suffix: "so‘m / oy",
    description: "Doimiy yuridik qo‘llab-quvvatlash kichik biznes uchun.",
    features: [
      "Oyiga 5 ta konsultatsiya",
      "Shartnomalarni tahlil qilish",
      "Hujjatlarni tayyorlash",
      "Email/telegram orqali javob 24 soat",
      "Sud oldidan vakillik (1 ish)",
    ],
    highlight: true,
  },
  {
    name: "Premium",
    price: "Kelishilgan",
    suffix: "individual",
    description: "Yirik biznes va murakkab ishlar uchun to‘liq xizmat.",
    features: [
      "Cheksiz konsultatsiya",
      "Sudda to‘liq vakillik",
      "Maxsus advokat biriktirish",
      "Bosqichli to‘lov tizimi",
      "Maxfiylik shartnomasi (NDA)",
      "24/7 favqulodda aloqa",
    ],
    highlight: false,
  },
];

export const videos = [
  {
    id: "qap5VRYkXSE",
    title: "Yangi tadbirkor uchun 5 ta huquqiy maslahat",
    category: "Korporativ",
    duration: "8:42",
    description: "Biznes ochishdan oldin bilishingiz kerak bo‘lgan eng muhim huquqiy nuanslar.",
  },
  {
    id: "9bZkp7q19f0",
    title: "Mehnat shartnomasi — nimaga e'tibor berish kerak?",
    category: "Mehnat",
    duration: "12:15",
    description: "Ish boshlashdan oldin shartnomada qanday bandlarni tekshirish lozim.",
  },
  {
    id: "kJQP7kiw5Fk",
    title: "Ajrim jarayoni: hujjatlardan sudgacha",
    category: "Oilaviy",
    duration: "15:30",
    description: "Bola, mol-mulk va alimentlar masalasi qanday hal qilinadi.",
  },
  {
    id: "M7lc1UVf-VE",
    title: "Ko‘chmas mulk sotib olishda 7 xato",
    category: "Ko‘chmas mulk",
    duration: "10:08",
    description: "Uy yoki yer sotib olganda yo‘l qo‘yiladigan eng katta xatolar.",
  },
  {
    id: "dQw4w9WgXcQ",
    title: "Merosni qanday rasmiylashtirish kerak?",
    category: "Meros",
    duration: "9:24",
    description: "Notarius, sud va meros guvohnomasi — qadamma-qadam yo‘riqnoma.",
  },
  {
    id: "L_jWHffIx5E",
    title: "Jinoyat ishida advokat roli",
    category: "Jinoyat",
    duration: "14:50",
    description: "Advokat qachon va qanday himoya qilishi mumkinligini tushuntiramiz.",
  },
];

export const serviceOptions = [
  "Jinoyat ishlari",
  "Korporativ huquq",
  "Oilaviy nizolar",
  "Mehnat huquqi",
  "Ko‘chmas mulk",
  "Shartnomalar",
  "Boshqa",
];

// Yangi: Ish jarayoni bosqichlari
export const workflow = [
  {
    step: "01",
    icon: Search,
    title: "Tahlil va konsultatsiya",
    description:
      "Ishingizni batafsil eshitamiz, hujjatlarni o'rganamiz va dastlabki yuridik xulosa beramiz.",
  },
  {
    step: "02",
    icon: ClipboardCheck,
    title: "Strategiya tayyorlash",
    description:
      "Sizga eng samarali yo'lni tanlaymiz va to'liq harakat rejasini yozma ravishda taqdim etamiz.",
  },
  {
    step: "03",
    icon: Handshake,
    title: "Shartnoma va kelishuv",
    description:
      "Shaffof tarif, aniq muddat va kafolatlar bilan rasmiy yuridik xizmat shartnomasi.",
  },
  {
    step: "04",
    icon: Trophy,
    title: "Ijro va natija",
    description:
      "Sud, davlat organlari va boshqa tomonlar bilan ishlaymiz — siz tinch yotasiz, biz natija olib kelamiz.",
  },
];

// Yangi: Tashkilotning yutuqlari/tan olish
export const achievements = [
  {
    icon: Trophy,
    year: "2024",
    title: "Toshkent shahri eng yaxshi yuridik firma",
    org: "Legal Awards Uzbekistan",
  },
  {
    icon: Award,
    year: "2023",
    title: "M&A bitimlari bo'yicha Top-5",
    org: "Chambers Asia-Pacific",
  },
  {
    icon: GraduationCap,
    year: "2022",
    title: "Yosh advokatlar uchun grant dasturi",
    org: "Adliya vazirligi",
  },
  {
    icon: BookOpen,
    year: "2021",
    title: "10 000+ bepul konsultatsiya",
    org: "Pro bono dasturi",
  },
];

// Yangi: Mijozlar sharhlari
export const testimonials = [
  {
    name: "Sardor Toshpo'latov",
    role: "CEO, Tashkent Holding",
    text: "Murakkab korporativ nizoda Advokatura jamoasi bizni qo'llab-quvvatladi. Strategik yondashuv va har bir tafsilotga e'tibor — natija barcha kutganimizdan ortiq.",
    rating: 5,
  },
  {
    name: "Nodira Karimova",
    role: "Restoran egasi",
    text: "Mehnat nizosida bir necha oy davomida ishonchli yordam ko'rsatdilar. Hozir kompaniyamiz HR hujjatlari mukammal tartibda.",
    rating: 5,
  },
  {
    name: "Otabek Yo'ldoshev",
    role: "IT startup founder",
    text: "Aktsioner kelishuvi va investitsiya raundi uchun shartnomalarni juda professional tarzda tayyorlab berdilar. Tavsiya qilaman.",
    rating: 5,
  },
  {
    name: "Gulnora Saidova",
    role: "Xususiy mijoz",
    text: "Meros masalasida 3 yil davom etgan nizoni 4 oyda hal qildilar. Sevara opaga alohida rahmat.",
    rating: 5,
  },
];

// Yangi: FAQ kategoriyalari
export const faqCategories = ["Umumiy", "Narxlar", "Maxfiylik", "Online xizmat"];

// Yangi: Aloqa uchun bo'limlar (departamentlar)
export const departments = [
  {
    name: "Korporativ bo'lim",
    email: "corporate@advokatura.uz",
    phone: "+998 71 200 00 11",
  },
  {
    name: "Jinoyat bo'limi",
    email: "criminal@advokatura.uz",
    phone: "+998 71 200 00 22",
  },
  {
    name: "Oilaviy va meros",
    email: "family@advokatura.uz",
    phone: "+998 71 200 00 33",
  },
  {
    name: "Umumiy savollar",
    email: "info@advokatura.uz",
    phone: "+998 71 200 00 00",
  },
];

// ============= QO'SHIMCHA MA'LUMOTLAR (kengaytirilgan bo'limlar uchun) =============

export const guarantees = [
  { title: "Mutlaq maxfiylik", text: "Har bir muloqot — advokat-mijoz maxfiyligi himoyasida." },
  {
    title: "Shaffof tarif",
    text: "Hech qanday yashirin to'lovlar — shartnoma birinchi kundan aniq.",
  },
  { title: "Bosqichli to'lov", text: "Katta summalarni bir vaqtda to'lash shart emas." },
  { title: "Yozma kafolat", text: "Har bir xizmat uchun yozma majburiyat va aniq muddat." },
  { title: "Tezkor javob", text: "24 soat ichida har qanday savolga rasmiy javob." },
  { title: "Real prognoz", text: "100% kafolat o'rniga — halol baholash va realistik strategiya." },
];

export const industries = [
  { name: "Bank va moliya", count: "120+ ish" },
  { name: "IT va Texnologiya", count: "85+ ish" },
  { name: "Ko'chmas mulk", count: "210+ ish" },
  { name: "Ishlab chiqarish", count: "95+ ish" },
  { name: "Savdo va Retail", count: "180+ ish" },
  { name: "Logistika", count: "60+ ish" },
  { name: "Farmatsevtika", count: "45+ ish" },
  { name: "Qurilish", count: "150+ ish" },
];

export const partners = [
  "Adliya vazirligi",
  "Notarial palata",
  "Advokatlar palatasi",
  "ICC Arbitraj",
  "Tashkent Stock Exchange",
  "Uzbekistan Bar Association",
];

export const offices = [
  {
    city: "Toshkent (Bosh ofis)",
    address: "Amir Temur ko'chasi 12, Yunusobod tumani",
    phone: "+998 71 200 00 00",
    hours: "Du-Ju 9:00 — 18:00, Sh 10:00 — 14:00",
  },
  {
    city: "Samarqand",
    address: "Registon ko'chasi 45, 2-qavat",
    phone: "+998 66 230 00 00",
    hours: "Du-Ju 9:00 — 18:00",
  },
  {
    city: "Buxoro",
    address: "Mustaqillik shoh ko'chasi 8",
    phone: "+998 65 220 00 00",
    hours: "Du-Ju 9:00 — 18:00",
  },
];

export const languages = [
  { code: "UZ", name: "O'zbek tili", level: "Ona tili" },
  { code: "RU", name: "Rus tili", level: "Erkin" },
  { code: "EN", name: "Ingliz tili", level: "Erkin (B2-C1)" },
  { code: "TR", name: "Turk tili", level: "O'rta" },
];

export const news = [
  { date: "2025-04-12", title: "Yangi tahririda Soliq kodeksi: korxonalar uchun nimalar o'zgardi" },
  { date: "2025-03-28", title: "Advokatura Law Firm xalqaro M&A bitimi loyihasini yopdi" },
  { date: "2025-02-19", title: "Pro bono dasturi: bu yil 2 500+ bepul konsultatsiya" },
  { date: "2025-01-30", title: "Bekzod Karimov Chambers Asia-Pacific reytingida" },
];

export const certifications = [
  "ISO 9001:2015 sifat menejmenti",
  "Adliya vazirligi litsenziyasi №AV-1234",
  "Uzbekistan Bar Association a'zosi",
  "ICC Arbitration Court akkreditatsiyasi",
  "GDPR Data Protection compliance",
];

export const consultationTypes = [
  {
    title: "Online (Zoom/Telegram)",
    desc: "Istalgan joydan video orqali — 30 daqiqa",
    price: "Bepul",
  },
  { title: "Ofisda yuzma-yuz", desc: "Toshkent markaziy ofisida — 30 daqiqa", price: "Bepul" },
  {
    title: "Yozma yuridik xulosa",
    desc: "Hujjatlarni tahlil + 5-7 sahifa xulosa",
    price: "Kelishilgan",
  },
  { title: "Express telefon", desc: "10 daqiqalik tezkor maslahat", price: "Bepul" },
];

export const videoBenefits = [
  "Murakkab huquqiy mavzular sodda tilda",
  "Real holatlardan misollar va tahlil",
  "Yangi qonun o'zgarishlari sharhi",
  "Ekspert advokatlardan amaliy maslahatlar",
];

export const videoStats = [
  { value: "50+", label: "Tayyor video" },
  { value: "120K+", label: "Tomoshalar" },
  { value: "8.5K", label: "Obunachilar" },
  { value: "4.9★", label: "O'rtacha reyting" },
];

export const caseStats = [
  { value: "1200+", label: "Yopilgan ish" },
  { value: "92%", label: "Yutuq darajasi" },
  { value: "$45M+", label: "Mijozlar foydasiga" },
  { value: "15+", label: "Yillik tajriba" },
];

export const expertiseAreas = [
  { area: "Sud jarayonlari", level: 95 },
  { area: "Korporativ huquq", level: 90 },
  { area: "Xalqaro arbitraj", level: 85 },
  { area: "Soliq nizolari", level: 88 },
  { area: "M&A bitimlari", level: 82 },
  { area: "IP va texnologiya", level: 78 },
];

export const bookingBenefits = [
  { title: "30 daqiqa bepul", text: "Birinchi konsultatsiya hech qanday majburiyatsiz." },
  { title: "Online yoki ofisda", text: "Sizga qulay formatni tanlang." },
  { title: "Maxfiylik kafolatlangan", text: "NDA shartnomasi avtomatik qo'llaniladi." },
  { title: "Yozma xulosa", text: "Suhbatdan keyin yozma tavsiya yuboramiz." },
];

export const bookingProcess = [
  { step: "01", title: "Bron qiling", text: "Formani 1 daqiqada to'ldiring." },
  { step: "02", title: "Tasdiq", text: "24 soat ichida sizga qo'ng'iroq qilamiz." },
  { step: "03", title: "Uchrashuv", text: "Belgilangan vaqtda online yoki ofisda." },
  { step: "04", title: "Yo'l xaritasi", text: "Yozma tavsiya va keyingi qadamlar." },
];

export const homePerks = [
  { title: "15+ yil tajriba", text: "Yuzlab muvaffaqiyatli ishlar." },
  { title: "40+ ekspert", text: "Har bir sohada ixtisoslashgan." },
  { title: "24/7 aloqa", text: "Telegram bot orqali doim yoningizda." },
  { title: "Bosqichli to'lov", text: "Mijozga qulay shartlar." },
];

export const homeFAQ = [
  {
    q: "Birinchi konsultatsiya pulli yoki bepul?",
    a: "Telegram bot va dastlabki 30 daqiqalik uchrashuv — bepul.",
  },
  { q: "Maxfiylik kafolatlanadimi?", a: "Ha, advokat-mijoz maxfiyligi qonun bilan himoyalangan." },
  {
    q: "Boshqa shahardan murojaat qilsam bo'ladimi?",
    a: "Albatta — online konsultatsiya va elektron hujjatlar bilan ishlaymiz.",
  },
];

export const cityBranches = [
  { city: "Toshkent", count: "Bosh ofis + 3 filial" },
  { city: "Samarqand", count: "1 filial" },
  { city: "Buxoro", count: "1 filial" },
  { city: "Andijon", count: "Hamkor ofis" },
  { city: "Namangan", count: "Hamkor ofis" },
];
