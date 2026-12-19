from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.handlers.common import fmt
from bot.keyboards.inline import mining_menu
from bot.models.user import User
from bot.services import mining_service
from bot.services.errors import GameError

router = Router()


async def mining_text(s: AsyncSession, user: User) -> tuple[str, str]:
    st = await mining_service.status(s, user)
    if st["state"] == "idle":
        body = f"Сессия не запущена. Награда за {st['duration'] // 60} мин: <b>{fmt(st['reward'])}</b> монет."
    elif st["state"] == "running":
        body = f"Идёт майнинг. Осталось: <b>{st['remaining'] // 60} мин {st['remaining'] % 60} сек</b>.\nНаграда: <b>{fmt(st['reward'])}</b> монет."
    else:
        body = f"Сессия завершена! Заберите <b>{fmt(st['reward'])}</b> монет."
    return f"⛏ <b>Майнинг</b>\nХешрейт: <b>{fmt(st['rate'])}</b> монет/ч\n\n{body}", st["state"]


@router.message(Command("mining"))
@router.message(F.text == "⛏ Майнинг")
async def msg_mining(message: Message, user: User, session: AsyncSession) -> None:
    text, state = await mining_text(session, user)
    await message.answer(text, reply_markup=mining_menu(state))


@router.callback_query(F.data == "mining:action")
async def cb_action(call: CallbackQuery, user: User, session: AsyncSession) -> None:
    st = await mining_service.status(session, user)
    try:
        if st["state"] == "idle":
            await mining_service.start(session, user)
        elif st["state"] == "ready":
            res = await mining_service.claim(session, user)
            await call.message.answer(f"💰 Получено <b>{fmt(res['reward'])}</b> монет и 1 ёлочный шар!")
    except GameError as e:
        await session.rollback()
        await call.answer(e.message, show_alert=True)
        return
    text, state = await mining_text(session, user)
    try:
        await call.message.edit_text(text, reply_markup=mining_menu(state))
    except Exception:
        pass
    await call.answer()
