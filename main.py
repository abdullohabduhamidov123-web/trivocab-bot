import asyncio
import logging
import sys
from zoneinfo import ZoneInfo

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.config import settings
from bot.database import get_users_for_daily_reminder, init_db
from bot.handlers import admin, onboarding, practice, translator
from bot.i18n import t
from bot.keyboards import daily_reminder_kb
from bot.middlewares import SubscriptionMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger("main")


async def send_daily_reminders(bot: Bot) -> None:
    """Send scheduled daily flashcard reminders to opted-in users."""
    targets = await get_users_for_daily_reminder()
    logger.info("Sending daily reminders to %d users...", len(targets))
    for user, word_count in targets:
        try:
            await bot.send_message(
                chat_id=user.telegram_id,
                text=t(user.ui_lang, "daily_reminder_msg", count=word_count),
                reply_markup=daily_reminder_kb(user.ui_lang),
            )
        except Exception as exc:
            logger.debug("Reminder skipped for %s: %s", user.telegram_id, exc)
        await asyncio.sleep(0.05)


async def start_health_server(port: int) -> web.AppRunner | None:
    """Tiny HTTP server so Render.com Free Web Service + UptimeRobot keep the bot alive 24/7."""
    app = web.Application()

    async def handle_health(_request: web.Request) -> web.Response:
        return web.Response(text="OK - Trilingual Dictionary Bot is running!")

    app.router.add_get("/", handle_health)
    app.router.add_get("/health", handle_health)

    runner = web.AppRunner(app)
    await runner.setup()
    try:
        site = web.TCPSite(runner, host="0.0.0.0", port=port)
        await site.start()
        logger.info("Health-check server listening on port %d", port)
        return runner
    except OSError as exc:
        logger.warning("Could not bind health-check port %d (continuing anyway): %s", port, exc)
        await runner.cleanup()
        return None


def _validate_env() -> bool:
    missing: list[str] = []
    if not settings.bot_token or settings.bot_token.startswith("PASTE_"):
        missing.append("BOT_TOKEN (@BotFather dan olingan token)")
    if not settings.gemini_api_key or settings.gemini_api_key.startswith("PASTE_"):
        missing.append("GEMINI_API_KEY (https://aistudio.google.com/apikey dan olingan kalit)")

    if missing:
        print("\n" + "=" * 68)
        print("❌ DIQQAT! .env faylida quyidagi ma'lumotlar kiritilmagan:")
        for item in missing:
            print(f"   • {item}")
        print("\n👉 '.env' faylini Bloknot (Notepad) da ochib, kalitlarni yozing va saqlang.")
        print("=" * 68 + "\n")
        return False
    return True


async def main() -> None:
    if not _validate_env():
        sys.exit(1)

    # Bind HTTP port immediately so cloud hosts (Render) detect the open port right away
    health_runner = await start_health_server(settings.port)

    await init_db()
    logger.info("Database initialized successfully.")

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Register forced-subscription middleware
    sub_mw = SubscriptionMiddleware()
    dp.message.middleware(sub_mw)
    dp.callback_query.middleware(sub_mw)

    # Register routers in priority order
    dp.include_router(admin.router)
    dp.include_router(onboarding.router)
    dp.include_router(practice.router)
    dp.include_router(translator.router)

    # Start daily reminder scheduler (Tashkent timezone)
    scheduler = AsyncIOScheduler(timezone=ZoneInfo("Asia/Tashkent"))
    scheduler.add_job(
        send_daily_reminders,
        trigger="cron",
        hour=settings.reminder_hour,
        minute=settings.reminder_minute,
        args=[bot],
        id="daily_flashcard_reminder",
        replace_existing=True,
    )
    scheduler.start()

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        me = await bot.get_me()
        logger.info("Bot @%s started polling! Ready to serve users.", me.username)
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        if health_runner:
            await health_runner.cleanup()
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
