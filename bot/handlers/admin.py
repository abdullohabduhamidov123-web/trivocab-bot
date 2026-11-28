import asyncio
import csv
import html
import io

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from bot.config import settings
from bot.database import (
    get_admin_stats,
    get_all_user_ids,
    get_all_users_with_word_counts,
    get_sub_settings,
    set_sub_settings,
)
from bot.keyboards import admin_cancel_kb, admin_panel_kb

router = Router(name="admin")


class AdminState(StatesGroup):
    waiting_broadcast = State()
    waiting_channel = State()


def _is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


async def _build_admin_dashboard() -> tuple[str, bool]:
    stats = await get_admin_stats()
    sub = await get_sub_settings()
    sub_on = sub["enabled"] == "1"
    ch_info = html.escape(sub["channel_id"] or "Sozlanmagan")
    sub_text = f"Yoqilgan ✅ ({ch_info})" if sub_on else f"O'chiq ❌ ({ch_info})"

    text = (
        "🛠 <b>Admin Boshqaruv Paneli</b>\n\n"
        f"👥 Jami kirganlar: <b>{stats['total_users']}</b>\n"
        f"✅ Ro'yxatdan o'tganlar (Ism-familiyali): <b>{stats['registered_users']}</b>\n"
        f"📦 Smart keshdagi tayyor so'zlar: <b>{stats['cached_words']}</b>\n"
        f"📚 Foydalanuvchilar saqlagan jami so'zlar: <b>{stats['saved_links']}</b>\n"
        f"📢 Majburiy obuna: <b>{sub_text}</b>"
    )
    return text, sub_on


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    if not _is_admin(message.from_user.id):
        return
    await state.clear()
    text, sub_on = await _build_admin_dashboard()
    await message.answer(text, reply_markup=admin_panel_kb(sub_on))


@router.callback_query(F.data == "adm:refresh")
async def cb_admin_refresh(callback: CallbackQuery) -> None:
    if not _is_admin(callback.from_user.id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    text, sub_on = await _build_admin_dashboard()
    await callback.answer("Yangilandi ✅")
    if callback.message:
        try:
            await callback.message.edit_text(text, reply_markup=admin_panel_kb(sub_on))
        except Exception:
            pass


@router.callback_query(F.data == "adm:cancel")
async def cb_admin_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(callback.from_user.id):
        return
    await state.clear()
    text, sub_on = await _build_admin_dashboard()
    await callback.answer("Bekor qilindi")
    if callback.message:
        await callback.message.edit_text(text, reply_markup=admin_panel_kb(sub_on))


@router.callback_query(F.data == "adm:list_users")
async def cb_list_users_chat(callback: CallbackQuery) -> None:
    if not _is_admin(callback.from_user.id):
        return
    rows = await get_all_users_with_word_counts()
    await callback.answer()
    if not callback.message:
        return
    if not rows:
        await callback.message.answer("📭 Hali foydalanuvchilar yo'q.")
        return

    lines = [f"👥 <b>Oxirgi kirgan foydalanuvchilar (Jami: {len(rows)} ta):</b>\n"]
    for idx, (u, wcount) in enumerate(rows[:30], start=1):
        name = html.escape(u.full_name or "Ro'yxatdan o'tmagan")
        uname = f" (@{html.escape(u.username)})" if u.username else ""
        lines.append(f"{idx}. <b>{name}</b>{uname} — {wcount} so'z [{u.ui_lang}]")
    if len(rows) > 30:
        lines.append(f"\n<i>...qolganlarini Excel (.csv) tugmasi orqali yuklab olishingiz mumkin.</i>")
    await callback.message.answer("\n".join(lines))


@router.callback_query(F.data == "adm:export_csv")
async def cb_export_users_csv(callback: CallbackQuery) -> None:
    if not _is_admin(callback.from_user.id):
        return
    await callback.answer("Fayl tayyorlanmoqda...")
    rows = await get_all_users_with_word_counts()

    sio = io.StringIO()
    # UTF-8 BOM so Microsoft Excel on Windows displays Cyrillic & Uzbek letters properly
    sio.write("\ufeff")
    writer = csv.writer(sio)
    writer.writerow(
        [
            "Telegram ID",
            "Ism va familiya",
            "Username",
            "Interfeys tili",
            "Ro'yxatdan o'tgan",
            "Saqlangan so'zlar soni",
            "Kunlik eslatma",
            "Qo'shilgan sana (UTC)",
        ]
    )
    for user, word_count in rows:
        writer.writerow(
            [
                user.telegram_id,
                user.full_name or "",
                f"@{user.username}" if user.username else "",
                user.ui_lang,
                "Ha" if user.is_registered else "Yo'q",
                word_count,
                "Yoqilgan" if user.daily_reminder else "O'chiq",
                user.created_at.strftime("%Y-%m-%d %H:%M") if user.created_at else "",
            ]
        )

    csv_bytes = sio.getvalue().encode("utf-8")
    doc = BufferedInputFile(csv_bytes, filename="users_list.csv")
    if callback.message:
        await callback.message.answer_document(
            document=doc,
            caption=f"📊 Jami foydalanuvchilar: <b>{len(rows)}</b> ta",
        )


@router.callback_query(F.data == "adm:broadcast")
async def cb_start_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.waiting_broadcast)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            "📢 <b>Ommaviy xabar yuborish (Broadcast)</b>\n\n"
            "Barcha foydalanuvchilarga yubormoqchi bo'lgan xabaringizni (matn, rasm yoki video) yuboring:",
            reply_markup=admin_cancel_kb(),
        )


@router.message(AdminState.waiting_broadcast)
async def process_broadcast(message: Message, state: FSMContext) -> None:
    if not _is_admin(message.from_user.id):
        return
    await state.clear()
    user_ids = await get_all_user_ids()
    status_msg = await message.answer(f"⏳ Xabar {len(user_ids)} ta foydalanuvchiga yuborilmoqda...")

    sent = 0
    failed = 0
    for uid in user_ids:
        try:
            await message.copy_to(chat_id=uid)
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.04)

    await status_msg.edit_text(
        f"✅ <b>Xabar yuborish yakunlandi!</b>\n\n"
        f"• Yetkazildi: <b>{sent}</b> ta\n"
        f"• Yetkazilmadi (bloklagan): <b>{failed}</b> ta"
    )


@router.callback_query(F.data == "adm:set_channel")
async def cb_set_channel(callback: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(callback.from_user.id):
        return
    await state.set_state(AdminState.waiting_channel)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            "⚙️ <b>Majburiy obuna kanalini sozlash</b>\n\n"
            "1. Avval ushbu botni kanalingizga <b>Admin</b> qilib qo'shing.\n"
            "2. Kanal username'ini yuboring (masalan: <code>@mening_kanalim</code>)\n"
            "yoki yopiq kanal bo'lsa: <code>-1001234567890 https://t.me/+inviteLink</code> ko'rinishida yozing:",
            reply_markup=admin_cancel_kb(),
        )


@router.message(AdminState.waiting_channel)
async def process_set_channel(message: Message, state: FSMContext) -> None:
    if not _is_admin(message.from_user.id) or not message.text:
        return
    parts = message.text.strip().split()
    ch_id = parts[0]
    if len(parts) > 1:
        ch_url = parts[1]
    elif ch_id.startswith("@"):
        ch_url = f"https://t.me/{ch_id.lstrip('@')}"
    else:
        ch_url = ""

    await set_sub_settings(enabled=True, channel_id=ch_id, channel_url=ch_url)
    await state.clear()
    text, sub_on = await _build_admin_dashboard()
    await message.answer("✅ Kanal saqlandi va majburiy obuna yoqildi!\n\n" + text, reply_markup=admin_panel_kb(sub_on))


@router.callback_query(F.data == "adm:toggle_sub")
async def cb_toggle_sub(callback: CallbackQuery) -> None:
    if not _is_admin(callback.from_user.id):
        return
    sub = await get_sub_settings()
    currently_on = sub["enabled"] == "1"
    if not currently_on and not sub["channel_id"]:
        await callback.answer("Avval «⚙️ Kanalni sozlash» orqali kanal kiriting!", show_alert=True)
        return
    await set_sub_settings(enabled=not currently_on)
    text, sub_on = await _build_admin_dashboard()
    await callback.answer("Holat o'zgardi ✅")
    if callback.message:
        await callback.message.edit_text(text, reply_markup=admin_panel_kb(sub_on))
