import logging
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware, Bot
from aiogram.enums import ChatMemberStatus
from aiogram.types import CallbackQuery, Message, TelegramObject

from bot.config import settings
from bot.database import get_sub_settings, get_user
from bot.i18n import t
from bot.keyboards import subscription_kb

logger = logging.getLogger(__name__)


async def is_user_subscribed(bot: Bot, user_id: int, channel_id: str) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=channel_id, user_id=user_id)
        return member.status in (
            ChatMemberStatus.CREATOR,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.RESTRICTED,
        )
    except Exception as exc:
        logger.warning("Failed to verify channel membership for %s in %s: %s", user_id, channel_id, exc)
        # Do not lock users out if bot was not promoted to admin in channel yet
        return True


class SubscriptionMiddleware(BaseMiddleware):
    """Enforce optional channel subscription configured dynamically via /admin."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user_obj = data.get("event_from_user")
        if not user_obj:
            return await handler(event, data)

        user_id = user_obj.id
        if user_id in settings.admin_ids:
            return await handler(event, data)

        # Allow /start, onboarding callbacks, and subscription check callback through
        if isinstance(event, Message) and event.text and event.text.startswith("/start"):
            return await handler(event, data)
        if isinstance(event, CallbackQuery) and event.data and (
            event.data.startswith("lang:init:") or event.data == "sub:check"
        ):
            return await handler(event, data)

        db_user = await get_user(user_id)
        if not db_user or not db_user.is_registered:
            return await handler(event, data)

        sub = await get_sub_settings()
        if sub["enabled"] != "1" or not sub["channel_id"]:
            return await handler(event, data)

        bot: Bot = data["bot"]
        if await is_user_subscribed(bot, user_id, sub["channel_id"]):
            return await handler(event, data)

        lang = db_user.ui_lang
        kb = subscription_kb(lang, sub["channel_url"])
        if isinstance(event, Message):
            await event.answer(t(lang, "sub_required"), reply_markup=kb)
        elif isinstance(event, CallbackQuery):
            await event.answer(t(lang, "sub_not_joined"), show_alert=True)
            if event.message:
                await event.message.answer(t(lang, "sub_required"), reply_markup=kb)
        return None
