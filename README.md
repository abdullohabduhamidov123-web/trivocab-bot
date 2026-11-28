# 🇺🇿🇬🇧🇷🇺 Uch Tilli (UZ-RU-EN) Lug'at va Tarjimon Telegram Bot

Ingliz va rus tillarini o'rganuvchilar uchun 100% bepul vositalar asosida qurilgan Telegram bot.

## Asosiy imkoniyatlar
- **3 tilli interfeys (`UZ / RU / EN`):** Birinchi kirishda foydalanuvchi o'ziga qulay tilni tanlaydi va **Ism-familiyasini** kiritadi.
- **Lug'at rejimi (1–4 so'zlik tushuncha va iboralar):**
  - Qolgan 2 tilga tarjima + inglizcha transkripsiya (`/mɪlk/`) + ruscha urg'u (`молоко́`)
  - 3 tilda ta'rif (*Definition*) va sinonimlar
  - 2 ta amaliy gapning 3 tildagi parallel tarjimasi
  - `[ 🔊 EN ]` va `[ 🔊 RU ]` ovozli talaffuz (`edge-tts` + `gTTS` zaxira + Telegram `file_id` kesh)
  - Imlo xatolarni (typo) avto-tuzatish va ko'p ma'noli so'zlarga eslatma
- **Matn rejimi (gaplar va uzun matnlar):** Matnni so'zma-so'z bo'lmasdan to'g'ridan-to'g'ri qolgan 2 ta tilga tarjima qiladi.
- **Smart Cache:** Bir marta qidirilgan so'z bazada saqlanadi — keyingi foydalanuvchilarga AI kvotasini sarflamay bir zumda chiqariladi.
- **🧠 Mustahkamlash (Flashcards):** Foydalanuvchining o'zi qidirgan so'zlari asosida Leitner tizimidagi kartochkalar mashqi + kunlik eslatma.
- **🛠 Admin panel (`/admin`):** Statistika, foydalanuvchilar ro'yxatini `.csv` (Excel) formatda yuklab olish, ommaviy xabar (broadcast) va majburiy obuna kanali.

---

## 1-bosqich: O'z kompyuteringizda ishga tushirish (2 daqiqa)

1. `.env` faylini Bloknotda ochib, 3 ta qiymatni yozing:
   - `BOT_TOKEN` — Telegramda `@BotFather` -> `/newbot` orqali olinadi.
   - `GEMINI_API_KEY` — https://aistudio.google.com/apikey sahifasidan **Create API key** bosib bepul olinadi.
   - `ADMIN_IDS` — Telegramda `@userinfobot` ga `/start` bosib o'z ID raqamingizni yozing.
2. `start_bot.bat` faylini ikki marta bosing!

---

## 2-bosqich: 24/7 bepul bulutli serverga joylash (0$ — bank kartasisiz)

1. **Bepul PostgreSQL baza (Neon.tech):**
   - https://neon.tech saytidan Google akkaunt orqali bepul ro'yxatdan o'ting.
   - Yangi loyiha ochib, `Connection string` (`postgresql://...`) nusxalab oling.
2. **GitHub:**
   - Ushbu papkadagi kodlarni GitHub akkountingizdagi yangi yopiq (Private) repozitoriyga yuklang (`.env` fayli `.gitignore` tufayli yuklanmaydi — xavfsiz).
3. **Render.com (Free Web Service):**
   - https://render.com saytiga GitHub orqali kiring -> **New +** -> **Web Service** -> repozitoriyngizni tanlang.
   - **Instance Type:** `Free` tanlang.
   - **Environment Variables** bo'limiga `BOT_TOKEN`, `GEMINI_API_KEY`, `ADMIN_IDS` va Neon'dan olingan `DATABASE_URL` ni kiriting.
   - **Deploy** tugmasini bosing. Tayyor bo'lgach `https://sizning-botingiz.onrender.com/health` manzili ishga tushadi.
4. **UptimeRobot (uxlab qolmasligi uchun):**
   - https://uptimerobot.com da bepul akkaunt oching -> **Add New Monitor** -> `HTTP(s)` -> URL ga `https://sizning-botingiz.onrender.com/health` ni qo'ying (har 5 daqiqada tekshirish). Bot 24/7 uxlamasdan ishlaydi!
