import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from bot.config import settings
from bot.database import (
    add_word_to_user,
    check_and_increment_daily_quota,
    find_cached_entry,
    get_entry_by_id,
    get_user,
    save_dictionary_entry,
    save_entry_audio_file_id,
)
from bot.formatter import format_dictionary_card, format_text_translation
from bot.i18n import t
from bot.keyboards import dictionary_card_kb, language_picker_kb
from bot.services.ai_service import (
    analyze_with_gemini,
    check_minute_rate_limit,
    is_obviously_long_text,
)
from bot.services.tts_service import synthesize_speech

logger = logging.getLogger(__name__)
router = Router(name="translator")


@router.callback_query(F.data.startswith("tts:"))
async def cb_play_pronunciation(callback: CallbackQuery) -> None:
    _, lang_code, entry_id_str = callback.data.split(":")
    entry_id = int(entry_id_str)
    user = await get_user(callback.from_user.id)
    ui_lang = user.ui_lang if user else "uz"

    entry = await get_entry_by_id(entry_id)
    if not entry or not callback.message:
        await callback.answer()
        return

    cached_file_id = entry.audio_en_file_id if lang_code == "en" else entry.audio_ru_file_id
    word_to_read = entry.word_en if lang_code == "en" else entry.word_ru
    flag = "🇬🇧" if lang_code == "en" else "🇷🇺"

    await callback.answer()

    if cached_file_id:
        try:
            await callback.message.answer_audio(
                audio=cached_file_id,
                caption=f"{flag} <b>{word_to_read}</b>",
            )
            return
        except Exception:
            pass

    try:
        mp3_bytes = await synthesize_speech(word_to_read, lang=lang_code)
        clean_title = word_to_read.replace("\u0301", "")
        audio_file = BufferedInputFile(mp3_bytes, filename=f"{lang_code}_{entry.id}.mp3")
        sent_msg = await callback.message.answer_audio(
            audio=audio_file,
            title=clean_title,
            performer="English" if lang_code == "en" else "Русский",
            caption=f"{flag} <b>{word_to_read}</b>",
        )
        if sent_msg.audio and sent_msg.audio.file_id:
            await save_entry_audio_file_id(entry.id, lang=lang_code, file_id=sent_msg.audio.file_id)
    except Exception as exc:
        logger.error("TTS error for entry %s (%s): %s", entry_id, lang_code, exc)
        await callback.message.answer(t(ui_lang, "audio_error"))


@router.message(~F.text)
async def handle_non_text(message: Message) -> None:
    user = await get_user(message.from_user.id)
    if not user or not user.is_registered:
        await message.answer(t("uz", "choose_lang"), reply_markup=language_picker_kb("lang:init"))
        return
    await message.answer(t(user.ui_lang, "voice_not_supported"))


@router.message(F.text)
async def handle_text_lookup_or_translation(message: Message, state: FSMContext) -> None:
    # Clear any active flashcard session if user directly types a new word/text
    await state.clear()

    user = await get_user(message.from_user.id)
    if not user or not user.is_registered:
        await message.answer(t("uz", "choose_lang"), reply_markup=language_picker_kb("lang:init"))
        return

    ui_lang = user.ui_lang
    raw_text = (message.text or "").strip()
    if not raw_text:
        return

    if len(raw_text) > settings.max_text_length:
        await message.answer(
            t(ui_lang, "text_too_long", length=len(raw_text), max_len=settings.max_text_length)
        )
        return

    long_text_flag = is_obviously_long_text(raw_text)

    # 1. Smart Cache lookup for words/phrases (0 AI cost, 0 rate-limit cost, instant!)
    if not long_text_flag:
        cached_entry = await find_cached_entry(raw_text)
        if cached_entry:
            await add_word_to_user(message.from_user.id, cached_entry.id)
            await message.answer(
                format_dictionary_card(cached_entry, ui_lang=ui_lang),
                reply_markup=dictionary_card_kb(cached_entry.id, lang=ui_lang),
            )
            return

    # 2. Rate-limit & daily free-tier protection (admins exempt)
    is_admin = message.from_user.id in settings.admin_ids
    if not is_admin:
        if not check_minute_rate_limit(message.from_user.id, settings.rate_limit_per_minute):
            await message.answer(t(ui_lang, "rate_limit_min"))
            return
        if not await check_and_increment_daily_quota(message.from_user.id, settings.rate_limit_per_day):
            await message.answer(t(ui_lang, "rate_limit_day", limit=settings.rate_limit_per_day))
            return

    wait_msg = await message.answer(t(ui_lang, "processing"))

    try:
        result = await analyze_with_gemini(raw_text, force_text_mode=long_text_flag)
        mode = result.get("mode", "text" if long_text_flag else "dictionary")

        if mode == "dictionary" and result.get("word_en") and result.get("word_uz") and result.get("word_ru"):
            is_typo = bool(result.get("is_typo", False))
            corrected = (result.get("corrected_word") or "").strip() if is_typo else ""
            entry = await save_dictionary_entry(result, raw_input=raw_text, is_typo=is_typo)
            await add_word_to_user(message.from_user.id, entry.id)

            card_html = format_dictionary_card(
                entry,
                ui_lang=ui_lang,
                source_lang=result.get("source_lang"),
                corrected_word=corrected,
            )
            await wait_msg.edit_text(
                card_html,
                reply_markup=dictionary_card_kb(entry.id, lang=ui_lang),
            )
        else:
            translated_html = format_text_translation(result, ui_lang=ui_lang)
            await wait_msg.edit_text(translated_html)

    except Exception as exc:
        logger.exception("Failed processing query '%s': %s", raw_text[:80], exc)
        await wait_msg.edit_text(t(ui_lang, "ai_error"))
