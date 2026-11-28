import html
import random

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.config import settings
from bot.database import (
    UserWord,
    delete_user_word,
    get_entry_by_id,
    get_flashcard_batch,
    get_user,
    get_user_stats,
    get_user_word_by_id,
    get_user_words_page,
    record_flashcard_review,
    toggle_user_reminder,
    upsert_user_lang,
)
from bot.formatter import LANG_FLAGS, format_dictionary_card
from bot.i18n import SUPPORTED_LANGS, all_menu_labels, t
from bot.keyboards import (
    dictionary_card_kb,
    flashcard_back_kb,
    flashcard_front_kb,
    language_picker_kb,
    main_menu_kb,
    my_words_page_kb,
    settings_kb,
)

router = Router(name="practice")


class FlashcardState(StatesGroup):
    in_session = State()


def _pick_card_word(uw: UserWord, prompt_lang: str) -> str:
    entry = uw.entry
    if prompt_lang == "en":
        return entry.word_en
    if prompt_lang == "ru":
        return entry.word_ru
    return entry.word_uz


async def _start_flashcards_for_user(user_id: int, send_func, state: FSMContext) -> None:
    user = await get_user(user_id)
    lang = user.ui_lang if user else "uz"

    batch = await get_flashcard_batch(user_id, limit=settings.flashcard_session_size)
    if not batch:
        await state.clear()
        await send_func(t(lang, "no_words_yet"))
        return

    uw_ids = [uw.id for uw in batch]
    prompt_lang = random.choice(("en", "ru", "uz"))
    await state.set_state(FlashcardState.in_session)
    await state.update_data(
        uw_ids=uw_ids,
        idx=0,
        knew=0,
        repeat=0,
        prompt_lang=prompt_lang,
        ui_lang=lang,
    )

    first = batch[0]
    word_str = html.escape(_pick_card_word(first, prompt_lang))
    await send_func(
        t(
            lang,
            "fc_header",
            current=1,
            total=len(uw_ids),
            flag=LANG_FLAGS[prompt_lang],
            word=word_str,
        ),
        reply_markup=flashcard_front_kb(lang),
    )


# ----------------- Flashcard Handlers -----------------


@router.message(F.text.in_(all_menu_labels("btn_practice")))
async def msg_start_practice(message: Message, state: FSMContext) -> None:
    await _start_flashcards_for_user(message.from_user.id, message.answer, state)


@router.callback_query(F.data == "fc:start_inline")
async def cb_start_practice_inline(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if callback.message:
        await _start_flashcards_for_user(callback.from_user.id, callback.message.answer, state)


@router.callback_query(FlashcardState.in_session, F.data == "fc:reveal")
async def cb_reveal_flashcard(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    uw_ids: list[int] = data.get("uw_ids", [])
    idx: int = data.get("idx", 0)
    lang: str = data.get("ui_lang", "uz")

    if idx >= len(uw_ids):
        await state.clear()
        await callback.answer()
        return

    uw = await get_user_word_by_id(uw_ids[idx])
    if not uw or not uw.entry:
        await callback.answer()
        return

    entry = uw.entry
    examples = entry.examples
    ex0 = examples[0] if examples else {"en": "—", "ru": "—", "uz": "—"}
    tr = f"<code>{html.escape(entry.transcription_en)}</code>" if entry.transcription_en else ""

    text = t(
        lang,
        "fc_revealed",
        current=idx + 1,
        total=len(uw_ids),
        uz=html.escape(entry.word_uz),
        en=html.escape(entry.word_en),
        tr=tr,
        ru=html.escape(entry.word_ru),
        ex_en=html.escape(ex0.get("en", "—")),
        ex_ru=html.escape(ex0.get("ru", "—")),
        ex_uz=html.escape(ex0.get("uz", "—")),
    )
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(text, reply_markup=flashcard_back_kb(entry.id, lang))


@router.callback_query(FlashcardState.in_session, F.data.startswith("fc:rate:"))
async def cb_rate_flashcard(callback: CallbackQuery, state: FSMContext) -> None:
    knew_flag = callback.data.endswith(":1")
    data = await state.get_data()
    uw_ids: list[int] = data.get("uw_ids", [])
    idx: int = data.get("idx", 0)
    knew_count: int = data.get("knew", 0)
    repeat_count: int = data.get("repeat", 0)
    lang: str = data.get("ui_lang", "uz")

    if idx < len(uw_ids):
        await record_flashcard_review(uw_ids[idx], knew=knew_flag)

    if knew_flag:
        knew_count += 1
    else:
        repeat_count += 1

    next_idx = idx + 1
    await callback.answer()

    if next_idx >= len(uw_ids):
        await state.clear()
        if callback.message:
            await callback.message.edit_text(
                t(lang, "fc_done", total=len(uw_ids), knew=knew_count, repeat=repeat_count)
            )
        return

    next_uw = await get_user_word_by_id(uw_ids[next_idx])
    if not next_uw or not next_uw.entry:
        await state.clear()
        if callback.message:
            await callback.message.edit_text(
                t(lang, "fc_done", total=next_idx, knew=knew_count, repeat=repeat_count)
            )
        return

    prompt_lang = random.choice(("en", "ru", "uz"))
    await state.update_data(
        idx=next_idx,
        knew=knew_count,
        repeat=repeat_count,
        prompt_lang=prompt_lang,
    )
    word_str = html.escape(_pick_card_word(next_uw, prompt_lang))
    if callback.message:
        await callback.message.edit_text(
            t(
                lang,
                "fc_header",
                current=next_idx + 1,
                total=len(uw_ids),
                flag=LANG_FLAGS[prompt_lang],
                word=word_str,
            ),
            reply_markup=flashcard_front_kb(lang),
        )


# ----------------- My Words (Mening so'zlarim) -----------------


@router.message(F.text.in_(all_menu_labels("btn_my_words")))
async def msg_my_words(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = await get_user(message.from_user.id)
    lang = user.ui_lang if user else "uz"
    items, total, pages = await get_user_words_page(message.from_user.id, page=1)
    if total == 0:
        await message.answer(t(lang, "no_words_yet"))
        return

    await message.answer(
        t(lang, "my_words_title", total=total, page=1, pages=pages),
        reply_markup=my_words_page_kb(items, page=1, total_pages=pages),
    )


@router.callback_query(F.data == "mw:noop")
async def cb_mw_noop(callback: CallbackQuery) -> None:
    await callback.answer()


@router.callback_query(F.data.startswith("mw:page:"))
async def cb_mw_page(callback: CallbackQuery) -> None:
    page = int(callback.data.split(":")[-1])
    user = await get_user(callback.from_user.id)
    lang = user.ui_lang if user else "uz"
    items, total, pages = await get_user_words_page(callback.from_user.id, page=page)
    await callback.answer()
    if not callback.message:
        return
    if total == 0:
        await callback.message.edit_text(t(lang, "no_words_yet"))
        return
    actual_page = max(1, min(page, pages))
    await callback.message.edit_text(
        t(lang, "my_words_title", total=total, page=actual_page, pages=pages),
        reply_markup=my_words_page_kb(items, page=actual_page, total_pages=pages),
    )


@router.callback_query(F.data.startswith("mw:view:"))
async def cb_mw_view(callback: CallbackQuery) -> None:
    _, _, entry_id_str, page_str = callback.data.split(":")
    entry_id, page = int(entry_id_str), int(page_str)
    user = await get_user(callback.from_user.id)
    lang = user.ui_lang if user else "uz"
    entry = await get_entry_by_id(entry_id)
    await callback.answer()
    if entry and callback.message:
        await callback.message.edit_text(
            format_dictionary_card(entry, ui_lang=lang),
            reply_markup=dictionary_card_kb(entry.id, lang=lang, back_page=page),
        )


@router.callback_query(F.data.startswith("mw:del:"))
async def cb_mw_delete(callback: CallbackQuery) -> None:
    _, _, entry_id_str, page_str = callback.data.split(":")
    entry_id, page = int(entry_id_str), int(page_str)
    user = await get_user(callback.from_user.id)
    lang = user.ui_lang if user else "uz"
    await delete_user_word(callback.from_user.id, entry_id)
    await callback.answer(t(lang, "word_deleted"))

    if not callback.message:
        return
    items, total, pages = await get_user_words_page(callback.from_user.id, page=page)
    if total == 0:
        await callback.message.edit_text(t(lang, "no_words_yet"))
        return
    actual_page = max(1, min(page, pages))
    await callback.message.edit_text(
        t(lang, "my_words_title", total=total, page=actual_page, pages=pages),
        reply_markup=my_words_page_kb(items, page=actual_page, total_pages=pages),
    )


# ----------------- Statistics & Settings -----------------


@router.message(F.text.in_(all_menu_labels("btn_stats")))
async def msg_stats(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = await get_user(message.from_user.id)
    lang = user.ui_lang if user else "uz"
    stats = await get_user_stats(message.from_user.id)
    joined_str = user.created_at.strftime("%Y-%m-%d") if (user and user.created_at) else "—"
    full_name = html.escape((user.full_name if user and user.full_name else message.from_user.full_name) or "—")

    await message.answer(
        t(
            lang,
            "stats_text",
            name=full_name,
            total=stats["total"],
            mastered=stats["mastered"],
            learning=stats["learning"],
            reviews=stats["reviews"],
            joined=joined_str,
        )
    )


def _render_settings_text(lang: str, reminder_on: bool) -> str:
    time_str = f"{settings.reminder_hour:02d}:{settings.reminder_minute:02d}"
    rem_status = t(lang, "status_on" if reminder_on else "status_off")
    return t(lang, "settings_text", time=time_str, reminder_status=rem_status)


@router.message(F.text.in_(all_menu_labels("btn_settings")))
async def msg_settings(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = await get_user(message.from_user.id)
    lang = user.ui_lang if user else "uz"
    rem_on = bool(user.daily_reminder) if user else False
    await message.answer(
        _render_settings_text(lang, rem_on),
        reply_markup=settings_kb(lang, rem_on),
    )


@router.callback_query(F.data == "set:toggle_rem")
async def cb_toggle_reminder(callback: CallbackQuery) -> None:
    new_state = await toggle_user_reminder(callback.from_user.id)
    user = await get_user(callback.from_user.id)
    lang = user.ui_lang if user else "uz"
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            _render_settings_text(lang, new_state),
            reply_markup=settings_kb(lang, new_state),
        )


@router.callback_query(F.data == "set:lang_menu")
async def cb_open_lang_menu(callback: CallbackQuery) -> None:
    user = await get_user(callback.from_user.id)
    lang = user.ui_lang if user else "uz"
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(lang, "choose_lang"),
            reply_markup=language_picker_kb("set:lang"),
        )


@router.callback_query(F.data.startswith("set:lang:"))
async def cb_change_lang(callback: CallbackQuery) -> None:
    lang = callback.data.split(":")[-1]
    if lang not in SUPPORTED_LANGS:
        lang = "uz"
    user = await upsert_user_lang(
        telegram_id=callback.from_user.id,
        username=callback.from_user.username,
        lang=lang,
    )
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            _render_settings_text(lang, bool(user.daily_reminder)),
            reply_markup=settings_kb(lang, bool(user.daily_reminder)),
        )
        await callback.message.answer(
            t(lang, "lang_updated"),
            reply_markup=main_menu_kb(lang),
        )
