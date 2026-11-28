"""Three-language (UZ / RU / EN) interface localization using safe HTML tags."""

SUPPORTED_LANGS = ("uz", "ru", "en")

TEXTS: dict[str, dict[str, str]] = {
    "uz": {
        "choose_lang": (
            "👋 <b>Assalomu alaykum! Xush kelibsiz!</b>\n"
            "Здравствуйте! Добро пожаловать!\n"
            "Hello! Welcome!\n\n"
            "🌐 Bot interfeysi tilini tanlang / Выберите язык / Choose language:"
        ),
        "ask_fullname": "✍️ Iltimos, <b>Ism va familiyangizni</b> kiriting (masalan: <i>Ali Valiyev</i>):",
        "invalid_fullname": "⚠️ Iltimos, ism va familiyangizni to'g'ri harflar bilan yozing (kamida 3 ta harf):",
        "welcome_ready": (
            "✅ Rahmat, <b>{name}</b>! Ro'yxatdan muvaffaqiyatli o'tdingiz.\n\n"
            "📖 <b>Bot qanday ishlaydi?</b>\n"
            "• <b>So'z yoki ibora yozing</b> (o'zbek, rus yoki ingliz tilida, masalan: <i>sut</i>, <i>give up</i>, <i>молоко</i>) — "
            "bot qolgan 2 tilga tarjima, ta'rif, sinonim, 2 tadan misol gap va ovozli talaffuz chiqarib beradi.\n"
            "• <b>Kattaroq matn yoki gap yuboring</b> — bot uni qolgan 2 ta tilga to'g'ridan-to'g'ri tarjima qilib beradi.\n"
            "• Siz qidirgan har bir so'z avtomatik saqlanadi — <b>🧠 Mustahkamlash</b> tugmasi orqali ularni Flashcard usulida yodlashingiz mumkin!\n\n"
            "👇 Hoziroq istalgan so'z yoki matn yozib ko'ring!"
        ),
        "welcome_back": (
            "👋 Xush kelibsiz, <b>{name}</b>!\n"
            "Istalgan so'z, ibora yoki matnni yozib yuboring (UZ / RU / EN)."
        ),
        "btn_practice": "🧠 Mustahkamlash",
        "btn_my_words": "📚 Mening so'zlarim",
        "btn_stats": "📊 Statistikam",
        "btn_settings": "⚙️ Sozlamalar",
        "typo_fixed": "✏️ <i>To'g'rilandi:</i> <b>{corrected}</b>",
        "label_definition": "📖 <b>Ta'rif (Definition):</b>",
        "label_synonyms": "🔄 <b>Sinonimlar / yaqin so'zlar:</b>",
        "label_examples": "💬 <b>Misol gaplar:</b>",
        "label_secondary": "💡 <i>Qo'shimcha ma'nosi:</i> {note}",
        "btn_listen_en": "🔊 EN eshitish",
        "btn_listen_ru": "🔊 RU eshitish",
        "text_translation_title": "🌐 <b>Matn tarjimasi:</b>",
        "processing": "⏳ <i>Tahlil qilinmoqda...</i>",
        "voice_not_supported": "ℹ️ Hozircha faqat <b>matnli xabarlar</b> qabul qilinadi. Iltimos, so'z yoki matnni yozib yuboring.",
        "text_too_long": "⚠️ Matn juda uzun ({length} belgi). Maksimal ruxsat etilgan uzunlik: <b>{max_len}</b> belgi.",
        "rate_limit_min": "⏳ Juda tez so'rov yuboryapsiz! Iltimos, 1 daqiqa kutib yana urinib ko'ring (saqlangan so'zlar va Flashcard mashqlari cheksiz).",
        "rate_limit_day": "⚠️ Bugungi yangi AI so'rovlar limitingiz ({limit} ta) tugadi. Ertaga yangilanadi! Ungacha <b>🧠 Mustahkamlash</b> bo'limida so'zlarni takrorlashingiz mumkin.",
        "ai_error": "⚠️ Kechirasiz, vaqtinchalik xatolik yuz berdi. Birozdan so'ng qayta urinib ko'ring.",
        "audio_error": "⚠️ Talaffuz faylini yuklashda xatolik yuz berdi.",
        "no_words_yet": (
            "📭 Sizda hali saqlangan so'zlar yo'q.\n"
            "Avval chatga istalgan so'z yozib qidiring (masalan: <i>sut</i>, <i>apple</i>, <i>книга</i>) — u avtomatik ro'yxatingizga qo'shiladi!"
        ),
        "fc_header": "🧠 <b>Flashcard mashqi</b> ({current}/{total})\n\nUshbu so'zning qolgan <b>2 ta tildagi</b> tarjimasini eslashga harakat qiling:\n\n{flag} <b>{word}</b>",
        "fc_revealed": (
            "🧠 <b>Flashcard mashqi</b> ({current}/{total})\n\n"
            "🇺🇿 <b>{uz}</b>\n"
            "🇬🇧 <b>{en}</b> {tr}\n"
            "🇷🇺 <b>{ru}</b>\n\n"
            "💬 <i>Misol:</i>\n"
            "• {ex_en}\n"
            "• {ex_ru}\n"
            "• {ex_uz}\n\n"
            "Topa oldingizmi?"
        ),
        "btn_reveal": "👀 Javobni ko'rish",
        "btn_knew": "✅ Esladim",
        "btn_repeat": "🔄 Yana qaytarilsin",
        "fc_done": (
            "🎉 <b>Mashq yakunlandi!</b>\n\n"
            "• Jami ko'rilgan so'zlar: <b>{total}</b> ta\n"
            "• Esladingiz: <b>{knew}</b> ta ✅\n"
            "• Qaytarishga qoldirildi: <b>{repeat}</b> ta 🔄\n\n"
            "Yana mashq qilish uchun <b>🧠 Mustahkamlash</b> tugmasini bosing yoki yangi so'z yozing!"
        ),
        "my_words_title": "📚 <b>Mening so'zlarim</b> (Jami: {total} ta | Sahifa {page}/{pages})\n\nSo'zni ko'rish uchun ustiga bosing yoki 🗑 orqali o'chiring:",
        "word_deleted": "🗑 So'z ro'yxatingizdan o'chirildi.",
        "btn_back_list": "⬅️ Ro'yxatga qaytish",
        "btn_delete_word": "🗑 Ro'yxatimdan o'chirish",
        "stats_text": (
            "📊 <b>Sizning statistikangiz:</b>\n\n"
            "👤 Ism-familiya: <b>{name}</b>\n"
            "📚 Jami saqlangan so'zlar: <b>{total}</b> ta\n"
            "✅ Yaxshi o'zlashtirilgan (3+ marta topilgan): <b>{mastered}</b> ta\n"
            "🔄 O'rganilayotgan so'zlar: <b>{learning}</b> ta\n"
            "🎯 Jami bajarilgan takrorlashlar: <b>{reviews}</b> marta\n"
            "📅 Ro'yxatdan o'tilgan sana: <b>{joined}</b>"
        ),
        "settings_text": (
            "⚙️ <b>Sozlamalar</b>\n\n"
            "🌐 Interfeys tili: <b>O'zbekcha 🇺🇿</b>\n"
            "🔔 Kunlik eslatma (soat {time}): <b>{reminder_status}</b>\n\n"
            "Kerakli amalni tanlang:"
        ),
        "status_on": "Yoqilgan ✅",
        "status_off": "O'chirilgan ❌",
        "btn_toggle_reminder_on": "🔔 Kunlik eslatmani yoqish",
        "btn_toggle_reminder_off": "🔕 Kunlik eslatmani o'chirish",
        "btn_change_lang": "🌐 Tilni o'zgartirish",
        "lang_updated": "✅ Interfeys tili yangilandi: <b>O'zbekcha 🇺🇿</b>",
        "daily_reminder_msg": (
            "🔔 <b>Kunlik eslatma!</b>\n\n"
            "Sizda takrorlash uchun <b>{count}</b> ta so'z bor. "
            "2 daqiqa vaqt ajratib so'zlarni mustahkamlab olasizmi? 👇"
        ),
        "btn_start_fc_now": "🧠 Mashqni boshlash",
        "sub_required": (
            "📢 Botdan to'liq va bepul foydalanish uchun iltimos rasmiy kanalimizga obuna bo'ling, "
            "so'ng <b>«✅ Obunani tekshirish»</b> tugmasini bosing:"
        ),
        "btn_join_channel": "➕ Kanalga o'tish",
        "btn_check_sub": "✅ Obunani tekshirish",
        "sub_not_joined": "❌ Siz hali kanalga obuna bo'lmadingiz!",
        "sub_confirmed": "✅ Rahmat! Endi botdan bemalol foydalanishingiz mumkin.",
    },
    "ru": {
        "choose_lang": (
            "👋 <b>Здравствуйте! Добро пожаловать!</b>\n\n"
            "🌐 Выберите язык интерфейса бота:"
        ),
        "ask_fullname": "✍️ Пожалуйста, введите ваше <b>Имя и Фамилию</b> (например: <i>Иван Иванов</i>):",
        "invalid_fullname": "⚠️ Пожалуйста, введите корректные Имя и Фамилию (минимум 3 буквы):",
        "welcome_ready": (
            "✅ Спасибо, <b>{name}</b>! Регистрация успешно завершена.\n\n"
            "📖 <b>Как работает бот?</b>\n"
            "• <b>Напишите слово или фразу</b> (на узбекском, русском или английском, например: <i>молоко</i>, <i>give up</i>, <i>sut</i>) — "
            "бот выдаст перевод на 2 других языка, определение, синонимы, по 2 примера предложений и озвучку.\n"
            "• <b>Отправьте предложение или большой текст</b> — бот переведёт его сразу на 2 других языка.\n"
            "• Каждое найденное слово сохраняется автоматически — тренируйте их по карточкам в разделе <b>🧠 Закрепление</b>!\n\n"
            "👇 Отправьте любое слово или текст прямо сейчас!"
        ),
        "welcome_back": (
            "👋 С возвращением, <b>{name}</b>!\n"
            "Отправьте любое слово, фразу или текст (UZ / RU / EN)."
        ),
        "btn_practice": "🧠 Закрепление",
        "btn_my_words": "📚 Мои слова",
        "btn_stats": "📊 Статистика",
        "btn_settings": "⚙️ Настройки",
        "typo_fixed": "✏️ <i>Исправлено:</i> <b>{corrected}</b>",
        "label_definition": "📖 <b>Определение (Definition):</b>",
        "label_synonyms": "🔄 <b>Синонимы / близкие слова:</b>",
        "label_examples": "💬 <b>Примеры предложений:</b>",
        "label_secondary": "💡 <i>Другое значение:</i> {note}",
        "btn_listen_en": "🔊 Озвучка EN",
        "btn_listen_ru": "🔊 Озвучка RU",
        "text_translation_title": "🌐 <b>Перевод текста:</b>",
        "processing": "⏳ <i>Перевожу и анализирую...</i>",
        "voice_not_supported": "ℹ️ Пока поддерживаются только <b>текстовые сообщения</b>. Пожалуйста, напишите слово или текст.",
        "text_too_long": "⚠️ Текст слишком длинный ({length} симв.). Максимум: <b>{max_len}</b> символов.",
        "rate_limit_min": "⏳ Слишком много запросов подряд! Подождите 1 минуту (карточки и сохранённые слова без лимитов).",
        "rate_limit_day": "⚠️ Дневной лимит новых AI-запросов ({limit}) исчерпан и обновится завтра! А пока можно повторить слова в разделе <b>🧠 Закрепление</b>.",
        "ai_error": "⚠️ Извините, произошла временная ошибка. Попробуйте чуть позже.",
        "audio_error": "⚠️ Не удалось загрузить аудио произношения.",
        "no_words_yet": (
            "📭 У вас пока нет сохранённых слов.\n"
            "Сначала напишите в чат любое слово (например: <i>молоко</i>, <i>apple</i>, <i>sut</i>) — оно автоматически добавится в ваш словарь!"
        ),
        "fc_header": "🧠 <b>Карточки (Flashcards)</b> ({current}/{total})\n\nПопробуйте вспомнить перевод этого слова на <b>2 других языка</b>:\n\n{flag} <b>{word}</b>",
        "fc_revealed": (
            "🧠 <b>Карточки (Flashcards)</b> ({current}/{total})\n\n"
            "🇺🇿 <b>{uz}</b>\n"
            "🇬🇧 <b>{en}</b> {tr}\n"
            "🇷🇺 <b>{ru}</b>\n\n"
            "💬 <i>Пример:</i>\n"
            "• {ex_en}\n"
            "• {ex_ru}\n"
            "• {ex_uz}\n\n"
            "Удалось вспомнить?"
        ),
        "btn_reveal": "👀 Показать ответ",
        "btn_knew": "✅ Помню",
        "btn_repeat": "🔄 Повторить ещё",
        "fc_done": (
            "🎉 <b>Тренировка завершена!</b>\n\n"
            "• Всего карточек: <b>{total}</b>\n"
            "• Вспомнили: <b>{knew}</b> ✅\n"
            "• На повторение: <b>{repeat}</b> 🔄\n\n"
            "Нажмите <b>🧠 Закрепление</b> для новой сессии или напишите новое слово!"
        ),
        "my_words_title": "📚 <b>Мои слова</b> (Всего: {total} | Стр. {page}/{pages})\n\nНажмите на слово для просмотра карточки или 🗑 для удаления:",
        "word_deleted": "🗑 Слово удалено из вашего списка.",
        "btn_back_list": "⬅️ Назад к списку",
        "btn_delete_word": "🗑 Удалить из моих слов",
        "stats_text": (
            "📊 <b>Ваша статистика:</b>\n\n"
            "👤 Имя и фамилия: <b>{name}</b>\n"
            "📚 Всего сохранённых слов: <b>{total}</b>\n"
            "✅ Выучено (3+ успешных повтора): <b>{mastered}</b>\n"
            "🔄 На изучении: <b>{learning}</b>\n"
            "🎯 Всего повторений: <b>{reviews}</b>\n"
            "📅 Дата регистрации: <b>{joined}</b>"
        ),
        "settings_text": (
            "⚙️ <b>Настройки</b>\n\n"
            "🌐 Язык интерфейса: <b>Русский 🇷🇺</b>\n"
            "🔔 Ежедневное напоминание (в {time}): <b>{reminder_status}</b>\n\n"
            "Выберите действие:"
        ),
        "status_on": "Включено ✅",
        "status_off": "Выключено ❌",
        "btn_toggle_reminder_on": "🔔 Включить напоминание",
        "btn_toggle_reminder_off": "🔕 Выключить напоминание",
        "btn_change_lang": "🌐 Изменить язык",
        "lang_updated": "✅ Язык интерфейса обновлён: <b>Русский 🇷🇺</b>",
        "daily_reminder_msg": (
            "🔔 <b>Ежедневное напоминание!</b>\n\n"
            "У вас <b>{count}</b> слов в словаре. Уделите 2 минуты на повторение карточек! 👇"
        ),
        "btn_start_fc_now": "🧠 Начать тренировку",
        "sub_required": (
            "📢 Для бесплатного использования бота подпишитесь на наш канал, "
            "затем нажмите <b>«✅ Проверить подписку»</b>:"
        ),
        "btn_join_channel": "➕ Перейти в канал",
        "btn_check_sub": "✅ Проверить подписку",
        "sub_not_joined": "❌ Вы ещё не подписались на канал!",
        "sub_confirmed": "✅ Спасибо! Теперь вы можете пользоваться ботом.",
    },
    "en": {
        "choose_lang": (
            "👋 <b>Hello! Welcome!</b>\n\n"
            "🌐 Choose the bot interface language:"
        ),
        "ask_fullname": "✍️ Please enter your <b>First and Last Name</b> (e.g., <i>John Smith</i>):",
        "invalid_fullname": "⚠️ Please enter a valid First and Last Name (at least 3 letters):",
        "welcome_ready": (
            "✅ Thank you, <b>{name}</b>! You are all set.\n\n"
            "📖 <b>How does this bot work?</b>\n"
            "• <b>Send a word or phrase</b> (in Uzbek, Russian, or English, e.g., <i>milk</i>, <i>give up</i>, <i>sut</i>) — "
            "you'll get translations into the other 2 languages, definitions, synonyms, 2 parallel example sentences, and audio pronunciation.\n"
            "• <b>Send a full sentence or longer text</b> — the bot will cleanly translate it into the other 2 languages.\n"
            "• Every word you look up is saved automatically — practice them anytime using <b>🧠 Practice</b> flashcards!\n\n"
            "👇 Type any word or text right now to try it out!"
        ),
        "welcome_back": (
            "👋 Welcome back, <b>{name}</b>!\n"
            "Send any word, phrase, or text (UZ / RU / EN)."
        ),
        "btn_practice": "🧠 Practice",
        "btn_my_words": "📚 My Words",
        "btn_stats": "📊 My Stats",
        "btn_settings": "⚙️ Settings",
        "typo_fixed": "✏️ <i>Corrected to:</i> <b>{corrected}</b>",
        "label_definition": "📖 <b>Definition:</b>",
        "label_synonyms": "🔄 <b>Synonyms / related words:</b>",
        "label_examples": "💬 <b>Example sentences:</b>",
        "label_secondary": "💡 <i>Other common meaning:</i> {note}",
        "btn_listen_en": "🔊 Listen EN",
        "btn_listen_ru": "🔊 Listen RU",
        "text_translation_title": "🌐 <b>Text Translation:</b>",
        "processing": "⏳ <i>Analyzing and translating...</i>",
        "voice_not_supported": "ℹ️ Only <b>text messages</b> are supported right now. Please type a word or text.",
        "text_too_long": "⚠️ Text is too long ({length} chars). Maximum allowed: <b>{max_len}</b> characters.",
        "rate_limit_min": "⏳ Too many requests at once! Please wait 1 minute (saved words and flashcards are unlimited).",
        "rate_limit_day": "⚠️ You reached today's new AI lookup limit ({limit}). It resets tomorrow! Meanwhile, review your words in <b>🧠 Practice</b>.",
        "ai_error": "⚠️ Sorry, a temporary error occurred. Please try again in a moment.",
        "audio_error": "⚠️ Could not load pronunciation audio.",
        "no_words_yet": (
            "📭 You don't have any saved words yet.\n"
            "Look up any word first (e.g., <i>milk</i>, <i>молоко</i>, <i>sut</i>) — it will be added to your vocabulary automatically!"
        ),
        "fc_header": "🧠 <b>Flashcard Practice</b> ({current}/{total})\n\nTry to recall this word in the <b>other 2 languages</b>:\n\n{flag} <b>{word}</b>",
        "fc_revealed": (
            "🧠 <b>Flashcard Practice</b> ({current}/{total})\n\n"
            "🇺🇿 <b>{uz}</b>\n"
            "🇬🇧 <b>{en}</b> {tr}\n"
            "🇷🇺 <b>{ru}</b>\n\n"
            "💬 <i>Example:</i>\n"
            "• {ex_en}\n"
            "• {ex_ru}\n"
            "• {ex_uz}\n\n"
            "Did you remember it?"
        ),
        "btn_reveal": "👀 Show Answer",
        "btn_knew": "✅ Got it",
        "btn_repeat": "🔄 Review again",
        "fc_done": (
            "🎉 <b>Session complete!</b>\n\n"
            "• Total cards reviewed: <b>{total}</b>\n"
            "• Remembered: <b>{knew}</b> ✅\n"
            "• Marked for review: <b>{repeat}</b> 🔄\n\n"
            "Tap <b>🧠 Practice</b> for another round or type a new word!"
        ),
        "my_words_title": "📚 <b>My Words</b> (Total: {total} | Page {page}/{pages})\n\nTap a word to open its card or 🗑 to remove it:",
        "word_deleted": "🗑 Word removed from your list.",
        "btn_back_list": "⬅️ Back to list",
        "btn_delete_word": "🗑 Remove from my words",
        "stats_text": (
            "📊 <b>Your Statistics:</b>\n\n"
            "👤 Name: <b>{name}</b>\n"
            "📚 Total saved words: <b>{total}</b>\n"
            "✅ Mastered (3+ recalls): <b>{mastered}</b>\n"
            "🔄 Still learning: <b>{learning}</b>\n"
            "🎯 Total flashcard reviews: <b>{reviews}</b>\n"
            "📅 Joined: <b>{joined}</b>"
        ),
        "settings_text": (
            "⚙️ <b>Settings</b>\n\n"
            "🌐 Interface language: <b>English 🇬🇧</b>\n"
            "🔔 Daily reminder (at {time}): <b>{reminder_status}</b>\n\n"
            "Choose an option:"
        ),
        "status_on": "Enabled ✅",
        "status_off": "Disabled ❌",
        "btn_toggle_reminder_on": "🔔 Enable daily reminder",
        "btn_toggle_reminder_off": "🔕 Disable daily reminder",
        "btn_change_lang": "🌐 Change language",
        "lang_updated": "✅ Interface language updated: <b>English 🇬🇧</b>",
        "daily_reminder_msg": (
            "🔔 <b>Daily Reminder!</b>\n\n"
            "You have <b>{count}</b> saved words. Take 2 minutes to review them with flashcards! 👇"
        ),
        "btn_start_fc_now": "🧠 Start Practice",
        "sub_required": (
            "📢 To use this bot for free, please join our channel first, "
            "then tap <b>«✅ Check subscription»</b>:"
        ),
        "btn_join_channel": "➕ Join Channel",
        "btn_check_sub": "✅ Check subscription",
        "sub_not_joined": "❌ You haven't joined the channel yet!",
        "sub_confirmed": "✅ Thank you! You can now use the bot.",
    },
}


def t(lang: str | None, key: str, **kwargs) -> str:
    """Translate UI key into user's selected language (fallback to 'uz')."""
    code = lang if lang in SUPPORTED_LANGS else "uz"
    template = TEXTS[code].get(key) or TEXTS["uz"].get(key, key)
    if kwargs:
        return template.format(**kwargs)
    return template


def all_menu_labels(key: str) -> set[str]:
    """Return the button text across all 3 languages for message routing."""
    return {TEXTS[lang][key] for lang in SUPPORTED_LANGS}
