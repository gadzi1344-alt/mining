from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.handlers.common import fmt
from bot.models.user import User
from bot.services import referral_service

router = Router()


async def refs_text(s: AsyncSession, user: User) -> str:
    o = await referral_service.overview(s, user)
    return (
        "👥 <b>Реферальная программа</b>\n\n"
        f"За каждого друга: <b>{fmt(o['bonus_inviter'])}</b> монет вам + бонус другу, "
        f"плюс <b>{o['percent']}%</b> от его майнинга.\n\n"
        f"Приглашено: <b>{o['count']}</b>\nЗаработано: <b>{fmt(o['earned'])}</b> монет\n\n"
        f"🔗 Ваша ссылка:\n<code>{o['link']}</code>"
    )


@router.callback_query(F.data == "menu:refs")
async def cb_refs(call: CallbackQuery, user: User, session: AsyncSession) -> None:
    await call.message.answer(await refs_text(session, user))
    await call.answer()


@router.message(Command("refs"))
async def msg_refs(message: Message, user: User, session: AsyncSession) -> None:
    await message.answer(await refs_text(session, user))
