import html
import re

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.database import (
    complete_user_registration,
    get_sub_settings,
    get_user,
    upsert_user_lang,
)
from bot.i18n import SUPPORTED_LANGS, t
from bot.keyboards import language_picker_kb, main_menu_kb
from bot.middlewares import is_user_subscribed

router = Router(name="onboarding")


class RegistrationState(StatesGroup):
    waiting_full_name = State()


def _is_valid_fullname(raw: str) -> bool:
    cleaned = re.sub(r"\s+", " ", (raw or "").strip())
    if len(cleaned) < 3 or len(cleaned) > 100:
        return False
    if cleaned.startswith("/"):
        return False
    letters = sum(1 for ch in cleaned if ch.isalpha())
    return letters >= 3


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    user = await get_user(message.from_user.id)
    if user and user.is_registered:
        await message.answer(
            t(user.ui_lang, "welcome_back", name=html.escape(user.full_name or message.from_user.full_name)),
            reply_markup=main_menu_kb(user.ui_lang),
        )
        return

    await message.answer(
        t("uz", "choose_lang"),
        reply_markup=language_picker_kb("lang:init"),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    user = await get_user(message.from_user.id)
    lang = user.ui_lang if user else "uz"
    name = html.escape((user.full_name if user and user.full_name else message.from_user.full_name) or "")
    await message.answer(
        t(lang, "welcome_ready", name=name),
        reply_markup=main_menu_kb(lang) if (user and user.is_registered) else None,
    )


@router.callback_query(F.data.startswith("lang:init:"))
async def cb_select_initial_lang(callback: CallbackQuery, state: FSMContext) -> None:
    lang = callback.data.split(":")[-1]
    if lang not in SUPPORTED_LANGS:
        lang = "uz"

    user = await upsert_user_lang(
        telegram_id=callback.from_user.id,
        username=callback.from_user.username,
        lang=lang,
    )
    await callback.answer()

    if user.is_registered and user.full_name:
        if callback.message:
            await callback.message.edit_text(t(lang, "lang_updated"))
            await callback.message.answer(
                t(lang, "welcome_back", name=html.escape(user.full_name)),
                reply_markup=main_menu_kb(lang),
            )
        return

    await state.set_state(RegistrationState.waiting_full_name)
    await state.update_data(ui_lang=lang)
    if callback.message:
        await callback.message.edit_text(t(lang, "ask_fullname"))


@router.message(RegistrationState.waiting_full_name)
async def process_full_name(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = data.get("ui_lang", "uz")

    if not message.text or not _is_valid_fullname(message.text):
        await message.answer(t(lang, "invalid_fullname"))
        return

    clean_name = re.sub(r"\s+", " ", message.text.strip())
    user = await complete_user_registration(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        full_name=clean_name,
    )
    await state.clear()

    await message.answer(
        t(user.ui_lang, "welcome_ready", name=html.escape(user.full_name or clean_name)),
        reply_markup=main_menu_kb(user.ui_lang),
    )


@router.callback_query(F.data == "sub:check")
async def cb_check_subscription(callback: CallbackQuery, bot: Bot) -> None:
    user = await get_user(callback.from_user.id)
    lang = user.ui_lang if user else "uz"
    sub = await get_sub_settings()

    if sub["enabled"] != "1" or not sub["channel_id"] or await is_user_subscribed(
        bot, callback.from_user.id, sub["channel_id"]
    ):
        await callback.answer()
        if callback.message:
            await callback.message.edit_text(t(lang, "sub_confirmed"))
    else:
        await callback.answer(t(lang, "sub_not_joined"), show_alert=True)
