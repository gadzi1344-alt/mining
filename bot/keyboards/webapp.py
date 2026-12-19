from aiogram.types import InlineKeyboardButton, WebAppInfo

from bot.config import settings


def webapp_button(text: str = "🎄 Открыть приложение") -> InlineKeyboardButton | None:
    if not settings.webapp_url:
        return None
    return InlineKeyboardButton(text=text, web_app=WebAppInfo(url=settings.webapp_url))
