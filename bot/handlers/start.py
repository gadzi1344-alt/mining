from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.handlers.common import fmt, name
from bot.keyboards.inline import main_menu
from bot.keyboards.reply import main_reply
from bot.models.user import User

router = Router()


@router.message(CommandStart())
async def start(message: Message, user: User, created: bool) -> None:
    text = (
        f"🎄 <b>С Новым годом, {name(user)}!</b>\n\n"
        "Добро пожаловать в <b>Новогодний майнинг</b>: добывай монеты, покупай устройства, "
        "обменивайся с друзьями и поднимайся в топ.\n"
    )
    if created:
        text += f"\n🎁 Стартовый подарок: <b>{fmt(settings.start_balance)}</b> монет и <b>{fmt(settings.start_gems)}</b> ёлочных шаров."
        if user.referrer_id:
            text += f"\n👥 Вы пришли по приглашению — бонус <b>{fmt(settings.referral_bonus_invitee)}</b> монет уже на счету."
    if not settings.webapp_url:
        text += "\n\n⚠️ Адрес WebApp ещё не задан — кнопка приложения недоступна."
    await message.answer(text, reply_markup=main_menu())
    await message.answer("Меню внизу ⬇️", reply_markup=main_reply())
