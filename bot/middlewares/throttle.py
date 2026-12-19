"""Простой антиспам: не чаще одного события в 0.5 с от пользователя."""
import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, TelegramObject


class ThrottleMiddleware(BaseMiddleware):
    def __init__(self, interval: float = 0.5) -> None:
        self.interval = interval
        self.last: dict[int, float] = {}

    async def __call__(self, handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
                       event: TelegramObject, data: dict[str, Any]) -> Any:
        tg = data.get("event_from_user")
        if tg is not None:
            now = time.monotonic()
            if now - self.last.get(tg.id, 0) < self.interval:
                if isinstance(event, CallbackQuery):
                    await event.answer()
                return None
            self.last[tg.id] = now
            if len(self.last) > 50_000:
                self.last.clear()
        return await handler(event, data)
