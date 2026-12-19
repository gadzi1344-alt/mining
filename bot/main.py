"""Точка входа: aiogram (polling) + FastAPI (WebApp/API) в одном процессе."""
import asyncio
import os
import socket

import uvicorn
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import MenuButtonWebApp, WebAppInfo

from bot.api.app import create_app
from bot.config import settings
from bot.db import init_db
from bot.handlers import admin, bank, mining, p2p, profile, promo, referrals, start, top
from bot.logging_setup import log, setup_logging
from bot.middlewares.auth import AuthMiddleware
from bot.middlewares.throttle import ThrottleMiddleware


async def main() -> None:
    setup_logging()
    await init_db()

    session = AiohttpSession(proxy=settings.telegram_proxy) if settings.telegram_proxy else AiohttpSession()
    # Только IPv4: при сломанном IPv6 соединение с api.telegram.org рвётся ("Cannot connect to host")
    if not settings.telegram_proxy:
        session._connector_init["family"] = socket.AF_INET
    bot = Bot(settings.bot_token, session=session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    # api.telegram.org может быть недоступен/медленный — пробуем несколько раз
    for attempt in range(1, 11):
        try:
            me = await bot.get_me()
            break
        except Exception as e:  # noqa: BLE001
            log.warning("telegram_unreachable", attempt=attempt, error=str(e)[:150])
            if attempt == 10:
                print("\nНе удалось подключиться к api.telegram.org. Включи VPN или задай TELEGRAM_PROXY в .env")
                raise
            await asyncio.sleep(3)
    settings.bot_username = me.username or ""
    # Render задаёт публичный адрес сервиса автоматически.
    webapp_url = settings.webapp_url or os.getenv("RENDER_EXTERNAL_URL", "")
    log.info("bot_started", username=me.username, webapp=webapp_url or "—")

    if webapp_url:
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(text="Играть", web_app=WebAppInfo(url=webapp_url))
        )

    dp = Dispatcher(storage=MemoryStorage())
    for mw in (ThrottleMiddleware(), AuthMiddleware()):
        dp.message.outer_middleware(mw)
        dp.callback_query.outer_middleware(mw)
    # admin раньше promo/start: его FSM-состояние не должно пересекаться с обычными
    dp.include_routers(admin.router, start.router, profile.router, mining.router, bank.router,
                       p2p.router, referrals.router, promo.router, top.router)

    server = uvicorn.Server(uvicorn.Config(create_app(), host="0.0.0.0", port=settings.port, log_level="warning"))
    await bot.delete_webhook(drop_pending_updates=True)
    log.info("web_started", port=settings.port)
    await asyncio.gather(server.serve(), dp.start_polling(bot, handle_signals=False))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
