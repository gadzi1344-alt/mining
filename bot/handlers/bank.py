from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.handlers.common import fmt
from bot.keyboards.inline import main_menu
from bot.models.user import User
from bot.services import bank_service

router = Router()


@router.message(Command("bank"))
@router.message(F.text == "🏦 Банк")
async def msg_bank(message: Message, user: User, session: AsyncSession) -> None:
    o = await bank_service.overview(session, user.id)
    await message.answer(
        "🏦 <b>Новогодний банк</b>\n\n"
        f"На руках: <b>{fmt(o['balance'])}</b> монет\nНа вкладе: <b>{fmt(o['vault'])}</b> монет "
        f"(+{o['interest_percent']}% в сутки)\n\nПополнять вклад и снимать деньги удобнее в приложении.",
        reply_markup=main_menu(),
    )
