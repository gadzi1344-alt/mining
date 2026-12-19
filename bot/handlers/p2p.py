from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards.inline import main_menu
from bot.models.user import User
from bot.services import p2p_service

router = Router()


@router.message(Command("p2p"))
@router.message(F.text == "🤝 P2P")
async def msg_p2p(message: Message, user: User, session: AsyncSession) -> None:
    orders = await p2p_service.list_orders(session, user)
    await message.answer(
        "🤝 <b>P2P-рынок</b>\n\nОбменивайте монеты на ёлочные шары с другими игроками.\n"
        f"Открытых ордеров сейчас: <b>{len(orders)}</b>.\nСоздавать и принимать ордера можно в приложении.",
        reply_markup=main_menu(),
    )
