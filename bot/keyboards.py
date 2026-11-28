from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from bot.database import UserWord
from bot.i18n import t


def language_picker_kb(prefix: str = "lang:init") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data=f"{prefix}:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data=f"{prefix}:ru"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data=f"{prefix}:en"),
            ]
        ]
    )


def main_menu_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(lang, "btn_practice")),
                KeyboardButton(text=t(lang, "btn_my_words")),
            ],
            [
                KeyboardButton(text=t(lang, "btn_stats")),
                KeyboardButton(text=t(lang, "btn_settings")),
            ],
        ],
        resize_keyboard=True,
        is_persistent=True,
    )


def dictionary_card_kb(entry_id: int, lang: str, back_page: int | None = None) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(text=t(lang, "btn_listen_en"), callback_data=f"tts:en:{entry_id}"),
            InlineKeyboardButton(text=t(lang, "btn_listen_ru"), callback_data=f"tts:ru:{entry_id}"),
        ]
    ]
    if back_page is not None:
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_delete_word"),
                    callback_data=f"mw:del:{entry_id}:{back_page}",
                )
            ]
        )
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back_list"),
                    callback_data=f"mw:page:{back_page}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def flashcard_front_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_reveal"), callback_data="fc:reveal")]
        ]
    )


def flashcard_back_kb(entry_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t(lang, "btn_listen_en"), callback_data=f"tts:en:{entry_id}"),
                InlineKeyboardButton(text=t(lang, "btn_listen_ru"), callback_data=f"tts:ru:{entry_id}"),
            ],
            [
                InlineKeyboardButton(text=t(lang, "btn_knew"), callback_data="fc:rate:1"),
                InlineKeyboardButton(text=t(lang, "btn_repeat"), callback_data="fc:rate:0"),
            ],
        ]
    )


def my_words_page_kb(items: list[UserWord], page: int, total_pages: int) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for uw in items:
        entry = uw.entry
        status_icon = "✅" if uw.box >= 3 else "📖"
        label = f"{status_icon} {entry.word_en} — {entry.word_uz} / {entry.word_ru}"
        if len(label) > 52:
            label = label[:49] + "..."
        rows.append(
            [
                InlineKeyboardButton(text=label, callback_data=f"mw:view:{entry.id}:{page}"),
                InlineKeyboardButton(text="🗑", callback_data=f"mw:del:{entry.id}:{page}"),
            ]
        )

    if total_pages > 1:
        nav_row: list[InlineKeyboardButton] = []
        if page > 1:
            nav_row.append(InlineKeyboardButton(text="⬅️", callback_data=f"mw:page:{page - 1}"))
        nav_row.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="mw:noop"))
        if page < total_pages:
            nav_row.append(InlineKeyboardButton(text="➡️", callback_data=f"mw:page:{page + 1}"))
        rows.append(nav_row)

    return InlineKeyboardMarkup(inline_keyboard=rows)


def settings_kb(lang: str, reminder_on: bool) -> InlineKeyboardMarkup:
    toggle_label = t(lang, "btn_toggle_reminder_off" if reminder_on else "btn_toggle_reminder_on")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=toggle_label, callback_data="set:toggle_rem")],
            [InlineKeyboardButton(text=t(lang, "btn_change_lang"), callback_data="set:lang_menu")],
        ]
    )


def daily_reminder_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_start_fc_now"), callback_data="fc:start_inline")]
        ]
    )


def subscription_kb(lang: str, channel_url: str) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if channel_url:
        rows.append([InlineKeyboardButton(text=t(lang, "btn_join_channel"), url=channel_url)])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_check_sub"), callback_data="sub:check")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_panel_kb(sub_enabled: bool) -> InlineKeyboardMarkup:
    sub_label = "🔓 Majburiy obunani O'CHIRISH" if sub_enabled else "🔒 Majburiy obunani YOQISH"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Statistikani yangilash", callback_data="adm:refresh")],
            [InlineKeyboardButton(text="👥 Foydalanuvchilar ro'yxati (chatda)", callback_data="adm:list_users")],
            [InlineKeyboardButton(text="📥 Foydalanuvchilar (.csv / Excel)", callback_data="adm:export_csv")],
            [InlineKeyboardButton(text="📢 Barchaga xabar yuborish", callback_data="adm:broadcast")],
            [InlineKeyboardButton(text="⚙️ Kanalni sozlash (@kanal)", callback_data="adm:set_channel")],
            [InlineKeyboardButton(text=sub_label, callback_data="adm:toggle_sub")],
        ]
    )


def admin_cancel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="adm:cancel")]
        ]
    )
