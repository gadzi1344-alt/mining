"""Сессия БД + авторегистрация пользователя + проверка бана."""
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

from bot.db import SessionLocal
from bot.services import user_service


class AuthMiddleware(BaseMiddleware):
    async def __call__(self, handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
                       event: TelegramObject, data: dict[str, Any]) -> Any:
        tg = data.get("event_from_user")
        if tg is None or tg.is_bot:
            return await handler(event, data)

        ref_id = None
        if isinstance(event, Message) and event.text and event.text.startswith("/start"):
            parts = event.text.split(maxsplit=1)
            if len(parts) == 2 and parts[1].startswith("ref_") and parts[1][4:].isdigit():
                ref_id = int(parts[1][4:])

        async with SessionLocal() as session:
            user, created = await user_service.ensure_user(session, tg.id, tg.username, tg.first_name or "", None, ref_id)
            if user.is_banned:
                await session.commit()
                if isinstance(event, CallbackQuery):
                    await event.answer("Аккаунт заблокирован", show_alert=True)
                elif isinstance(event, Message):
                    await event.answer("⛔ Ваш аккаунт заблокирован.")
                return None
            data.update(session=session, user=user, created=created)
            try:
                result = await handler(event, data)
            except Exception:
                await session.rollback()
                raise
            await session.commit()
            return result
