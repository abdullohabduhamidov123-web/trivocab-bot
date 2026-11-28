# Uch tilli (UZ-RU-EN) Telegram lug'at va tarjimon bot: Brainstorm / Discovery Notes
Date: 2026-11-28 · Goal: Ingliz va rus tillarini o'rganuvchilar uchun 3 tilli (o'zbek, rus, ingliz) lug'at va matn tarjimon Telegram botining barcha funksional va texnik qarorlarini aniqlab olish.

## Summary / key decisions
- **Maqsadli auditoriya:** Ingliz va rus tillarini o'rganayotgan foydalanuvchilar.
- **Tillar uchligi:** O'zbek, Rus, Ingliz (foydalanuvchi qaysi birida yozsa, qolgan ikkita qarama-qarshi tilga o'giriladi).
- **So'z / Ibora rejimi (1–4 so'zlik yagona tushuncha, qo'shma fe'l, idioma):**
  - Uchala tilda so'z + so'z turkumi + inglizcha transkripsiya (`/mɪlk/`) + ruscha urg'u (`молоко́`).
  - **Definition (ta'rif):** EN, RU va UZ tillarining uchtasida ham qisqa va tushunarli ta'rif.
  - **Sinonimlar / yaqin so'zlar:** EN, RU va UZ uchun (aniq sinonimi bo'lmasa `—` yoki yaqin ma'nodosh so'z).
  - **Misol gaplar:** 2 ta gap olinib, har birining EN / RU / UZ parallel tarjimasi yonma-yon ko'rsatiladi.
  - **Talaffuz:** Inline tugmalar orqali `[ 🔊 EN eshitish ]` va `[ 🔊 RU eshitish ]` ovozli talaffuzi.
- **Alifbo, xatolar va ko'p ma'nolilik:**
  - O'zbekcha kirill va lotin (barcha turdagi apostroflar bilan) teng tushuniladi; javobdagi o'zbekcha matn yagona standart **lotin alifbosida** chiqadi.
  - Imlo xatolar (typo) avtomatik tuzatiladi (`✏️ To'g'rilandi: ...`) va bazaga faqat to'g'ri yozilgan so'z saqlanadi.
  - Ko'p ma'noli so'zlarda eng asosiy ma'no to'liq yoritiladi, ikkinchi keng tarqalgan ma'nosi pastda 1 qator eslatma sifatida beriladi.
- **Matn rejimi (tugallangan gap yoki 4–5 tadan ko'p so'zli matn):**
  - So'zma-so'z tahlil qilinmaydi, faqat matnning o'zi qolgan 2 ta tilga tarjima qilinadi.
- **So'zlarni mustahkamlash:**
  - Lug'at rejimida qidirilgan har bir so'z foydalanuvchining shaxsiy ro'yxatiga **avtomatik** saqlanadi.
  - **Flashcard formatida** ishlaydi: har bir seansda **10 tadan so'z** (kam bo'lsa — boricha) beriladi; old tomonda tasodifiy til (🇬🇧 EN / 🇷🇺 RU / 🇺🇿 UZ) chiqadi -> foydalanuvchi qolgan 2 tilni eslaydi -> `[ 👀 Javobni ko'rish ]` bosilganda uchala til + 1 ta misol gap ochiladi -> `[ ✅ Esladim ]` yoki `[ 🔄 Yana qaytarilsin ]` (qiynalgan so'zlar tez-tez takrorlanadi).
  - Menyudagi `🧠 Mustahkamlash` tugmasi orqali ishga tushadi + sozlamalarda kunlik eslatmani yoqish/o'chirish imkoni bo'ladi.
- **Ko'p tilli interfeys (i18n) va Ro'yxatdan o'tish (Onboarding):**
  - Foydalanuvchi `/start` bosib birinchi marta kirganda bot dastlab **interfeys tilini tanlashni** so'raydi (`🇺🇿 O'zbekcha | 🇷🇺 Русский | 🇬🇧 English` tugmalari orqali).
  - So'ngra tanlangan tilda **Ism va familiyasini** so'rab, saqlab oladi va asosiy menyuni ochadi.
  - Botning barcha tugmalari va xabarlari tanlangan tilda (`UZ / RU / EN`) ishlaydi:
    - 4 ta menyu tugmasi: `🧠 Mustahkamlash`, `📚 Mening so'zlarim` (sahifalash va o'chirish), `📊 Statistikam`, `⚙️ Sozlamalar` (tilni o'zgartirish, kunlik eslatma va yordam).
  - MVP bosqichida faqat **matnli xabarlar** qabul qilinadi (voice/rasm keyingi bosqichga qoldiriladi).
- **Byudjet cheklovi (0$ xarajat):** Bot mutlaqo **hech qanday moliyaviy xarajatlarsiz (100% bepul)** ishlashi shart. Tashqi sozlashlarni (token, kalit olish, joylash) qadam-baqadam ko'rsatma asosida foydalanuvchining o'zi bajaradi.
- **AI, Kesh va TTS steki:**
  - **Google Gemini API (`gemini-2.5-flash` Free Tier)** — 3 tilli lug'at va matn tarjimasi uchun.
  - **Smart Cache (umumiy so'zlar bazasi):** Bir marta qidirilgan so'z/ibora bazada saqlanadi, keyingi foydalanuvchilarga AI kvotasini sarflamay tayyor chiqariladi.
  - **Bepul TTS:** `edge-tts` (zaxirada `gTTS`) + Telegram `file_id` keshlash.
- **Dasturlash steki va Hosting (0$ reja):**
  - **Python + `aiogram 3` + `SQLAlchemy` (async)** — ham lokal `SQLite`, ham bulutli `PostgreSQL` bilan birdek ishlaydi.
  - **1-bosqich:** Foydalanuvchining o'z kompyuterida (`SQLite` bilan) sinovdan o'tkazish.
  - **2-bosqich (24/7 bepul):** GitHub + **Render.com** (Free Web Service) + **Neon.tech / Supabase** (bepul PostgreSQL baza, ma'lumotlar o'chib ketmasligi uchun) + **UptimeRobot** (uxlab qolmasligi uchun ping) — bank kartasisiz 100% bepul.
- **Admin panel, Majburiy obuna va Himoya limitlari:**
  - `/admin` panel (faqat admin Telegram ID uchun): statistika, foydalanuvchilar ro'yxatini (ism-familiya, username, sana, so'zlar soni) `.csv`/Excel formatda yuklab olish, ommaviy xabar yuborish (broadcast).
  - Majburiy kanal obunasi: admin paneldan dinamik kanal qo'shish va yoqish/o'chirish (dastlab o'chiq).
  - Kvota himoyasi: keshdagi so'zlar va Flashcard mashqlari cheksiz; yangi AI so'rovlariga bitta foydalanuvchi uchun daqiqasiga 8 ta / kuniga 60 ta va matn uzunligiga 1500 belgigacha chegara.
- **Fayllar joylashuvi:** Barcha qaydlar va bo'lajak loyiha fayllari `Desktop\Telegram bot` papkasida saqlanadi.

## Q&A log
### Q1 — So'z/ibora va kattaroq matn chegarasi + Mustahkamlash g'oyasi
- Asked: 2–3 so'zlik iboralar lug'at rejimida chiqsinmi va qayerdan boshlab "kattaroq matn" hisoblansin?
- Captured:
  - Tavsiya tasdiqlandi: 1–4 so'zlik yagona tushuncha va iboralar **lug'at rejimida**, tugallangan gaplar yoki 4–5+ so'zli matnlar **matn tarjimasi rejimida** ishlaydi.
  - Qo'shimcha talab ("qancha so`z yodlagan bo`lsa, uni mustahkamlovchi funksyasi ham bo`lsin. U faqat o`zi so`ragan so`zlar bo`yicha"): foydalanuvchining o'zi qidirgan so'zlari bazada saqlanadi va faqat o'sha so'zlar yuzasidan mustahkamlash mashqlari bo'ladi.
- Flags: Yo'q.

### Q2 — So'zlarni mustahkamlash (mashq) mexanikasi
- Asked: So'zlarni saqlash tartibi (avtomatik vs tugma), mashq formati (Test vs Flashcard) va ishga tushish vaqti (menyu tugmasi vs kunlik eslatma) qanday bo'lsin?
- Captured:
  1. **Avtomatik saqlash** (tavsiya tasdiqlandi): Lug'at rejimida so'ralgan barcha so'zlar foydalanuvchi ro'yxatiga avtomatik tushadi.
  2. **Flashcard formati** ("Flash card formati yaxshi (ham rus/eng/uzb)"): uchala tilni qamrab oluvchi kartochka usuli tanlandi (so'z ko'rsatiladi -> foydalanuvchi eslashga harakat qiladi -> ochib tekshiradi va o'zini baholaydi; qiyin so'zlar ko'proq qaytariladi).
  3. **Menyu + Kunlik eslatma** (tavsiya tasdiqlandi): Asosan menyudagi tugma orqali va xohishga ko'ra kunlik eslatma bilan ishlaydi.
- Flags: Yo'q.

### Q3 — Lug'at kartochkasining ko'rinishi, ta'rif/sinonim/misol tillari va ovozli talaffuz
- Asked: Kartochkada ta'rif (definition), sinonimlar, 2 ta misol gap qaysi tillarda chiqishi va transkripsiya/urg'u + ovozli talaffuz tugmalari bo'lishi ma'qulmi?
- Captured:
  - Tavsiya etilgan namuna to'liq tasdiqlandi ("maqul"):
    - Bosh qismda: UZ, EN (`/transkripsiya/`), RU (`ург'у́`) va so'z turkumi.
    - Definition: EN, RU, UZ uchala tilda.
    - Sinonimlar: EN, RU, UZ uchala tilda.
    - Misollar: 2 ta gap va har birining 3 tilda parallel tarjimasi.
    - Inline tugmalar: `[ 🔊 EN eshitish ]` va `[ 🔊 RU eshitish ]`.
- Flags: Yo'q.

### Q4 — Alifbo (lotin/kirill), imlo xatolar va ko'p ma'noli so'zlar
- Asked: Kirilldagi o'zbekcha so'zlar, imlo xatolar (typo) va ko'p ma'noli so'zlar qanday ishlanishi kerak?
- Captured:
  - Tavsiya tasdiqlandi ("xa"):
    - Kirill va lotindagi o'zbekcha so'zlar tushuniladi, natijadagi o'zbekcha matn standart lotinda chiqadi.
    - Imlo xatolar avtomatik to'g'rilanadi va shaxsiy lug'atga to'g'ri shakli saqlanadi.
    - Ko'p ma'noli so'zlarning eng ko'p ishlatiladigan ma'nosi to'liq beriladi, ikkinchi ma'nosi qisqa 1 qator eslatma qilinadi.
- Flags: Yo'q.

### Q5 — Asosiy menyu bo'limlari va kiruvchi xabar turlari
- Asked: Bot menyusida qanday bo'limlar bo'lsin va ovozli xabar (voice) ham kerakmi yoki faqat matnmi?
- Captured:
  - Tavsiya tasdiqlandi ("maqul"):
    - 4 ta menyu tugmasi: `🧠 Mustahkamlash`, `📚 Mening so'zlarim` (ko'rish va o'chirish), `📊 Statistikam`, `⚙️ Sozlamalar`.
    - MVP versiyada faqat matnli xabarlar qayta ishlanadi.
- Flags: Yo'q.

### Q6 — AI dvigateli, 0$ xarajat talabi va Ism-familiya so'rash
- Asked: AI API, keshlash va bepul TTS kombinatsiyasi qanday bo'lsin?
- Captured:
  - Tanlov: **Gemini API + Smart keshlash + bepul TTS** ("1 chisi Gemini API + keshlash + bepul TTS").
  - Muhim shart ("Menga hech qanday harajatlarsiz bo`lishi kerak bot. Keyin nimadur qil diseng ozim orgatib tursen ozim qilaman"): Bot 100% bepul vositalar ustiga qurilishi kerak; kerakli ro'yxatdan o'tish/kalit olish qadamlarini o'rgatib tursak foydalanuvchining o'zi bajaradi.
  - Qo'shimcha talab ("Bot foydalanuvchi birinchi ishlatishni boshlaganda ism familyasini sorasin"): `/start` bosilganda birinchi marta kirgan foydalanuvchidan Ism-familiyasi so'rab olinadi.
- Flags: Yo'q.

### Q7 — Dasturlash steki, ma'lumotlar bazasi va 24/7 bepul hosting
- Asked: Bot faqat kompyuterda ishlashimi yoki bank kartasisiz 24/7 bepul bulutli serverga (Render + Neon/Supabase + UptimeRobot) ham chiqarishga moslab yozilsinmi?
- Captured:
  - Tavsiya tasdiqlandi ("maqul"): Python (`aiogram 3`) da avval lokal `SQLite` bilan kompyuterda tekshirib olinadi, so'ngra GitHub + Render + Neon PostgreSQL + UptimeRobot orqali 100% bepul 24/7 rejimga chiqariladi.
- Flags: Yo'q.

### Q8 — Admin panel, majburiy obuna va bepul API limitini himoyalash
- Asked: Admin panel imkoniyatlari, kanalga majburiy obuna va spam/kvota chegaralari qanday bo'lsin?
- Captured:
  - Tavsiya tasdiqlandi ("xa"):
    - `/admin` panel: statistika, foydalanuvchilar ro'yxatini `.csv`/Excel qilib yuklab olish, barchaga xabar yuborish (broadcast).
    - Majburiy obuna: admin paneldan yoqib-o'chiriladigan (boshida o'chiq).
    - AI himoya limiti: kesh va Flashcard cheksiz; yangi AI so'rovlariga 8/daq, 60/kun, matnga 1500 belgi limit.
- Flags: Yo'q.

### Q9 — Bot interfeys tili (i18n) va Flashcard seansi uzunligi
- Asked: Bot menyusi/xabarlari qaysi tilda bo'lsin va Flashcard seansi nechta so'zdan iborat bo'lsin?
- Captured:
  1. **3 tilli interfeys tanlovi** ("qaysi tilda bo`lishini foydalanuvchi o`zi tanlasin eng/uzb/rus tugmalari orqali boshida savol berisin bot"): Foydalanuvchi birinchi kirganda `UZ / RU / EN` tugmalari orqali bot tilini o'zi tanlaydi (so'ngra tanlangan tilda Ism-familiyasi so'raladi; `⚙️ Sozlamalar` orqali keyinchalik ham o'zgartira oladi).
  2. **Flashcard seansi** ("maqul"): Har seansda 10 tadan so'z (kam bo'lsa boricha), tasodifiy til ko'rsatilib qolgan 2 til eslanadi, javobda 3 til + 1 misol gap chiqadi, o'z-o'zini baholash tugmalari bilan.
- Flags: Yo'q.

## Open flags (pending input)
- **Ishga tushirish bosqichida kerak bo'ladigan ma'lumotlar** -> Foydalanuvchi (mening qadam-baqadam ko'rsatmam bilan olinadi):
  1. `BOT_TOKEN` (`@BotFather` orqali bepul ochiladi)
  2. `GEMINI_API_KEY` (Google AI Studio orqali bepul olinadi)
  3. `ADMIN_ID` (Foydalanuvchining o'z Telegram ID raqami)
