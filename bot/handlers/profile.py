from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.handlers.common import fmt, name
from bot.keyboards.inline import main_menu
from bot.models.user import User
from bot.repositories import wallet_repo
from bot.services import bank_service, mining_service, referral_service, top_service

router = Router()


async def profile_text(s: AsyncSession, user: User) -> str:
    await bank_service.accrue(s, user.id)
    w = await wallet_repo.get_wallet(s, user.id)
    st = await mining_service.status(s, user)
    devices = await mining_service.user_devices(s, user.id)
    refs = await referral_service.count(s, user.id)
    rank = await top_service.rank(s, user, "balance")
    state = {"idle": "не запущен", "running": f"идёт, осталось {st['remaining'] // 60} мин", "ready": "готово — забери награду"}[st["state"]]
    return (
        f"👤 <b>{name(user)}</b>" + (f" (@{user.username})" if user.username else "") + "\n\n"
        f"💰 Баланс: <b>{fmt(w.balance)}</b> монет\n"
        f"🏦 На вкладе: <b>{fmt(w.vault)}</b>\n"
        f"🔮 Ёлочные шары: <b>{fmt(w.gems)}</b>\n"
        f"⛏ Майнинг: {state}, хешрейт <b>{fmt(st['rate'])}</b>/ч\n"
        f"🖥 Устройств (уровней): <b>{sum(d.level for d in devices)}</b>\n"
        f"👥 Рефералов: <b>{refs}</b>\n"
        f"🏆 Место в топе: <b>#{rank}</b>\n\n"
        f"🔗 Ваша ссылка:\n<code>{referral_service.ref_link(user)}</code>"
    )


@router.callback_query(F.data == "menu:profile")
async def cb_profile(call: CallbackQuery, user: User, session: AsyncSession) -> None:
    await call.message.answer(await profile_text(session, user), reply_markup=main_menu())
    await call.answer()


@router.message(Command("profile"))
@router.message(F.text == "👤 Профиль")
async def msg_profile(message: Message, user: User, session: AsyncSession) -> None:
    await message.answer(await profile_text(session, user), reply_markup=main_menu())
