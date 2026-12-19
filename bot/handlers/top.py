from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.handlers.common import fmt
from bot.keyboards.inline import top_tabs
from bot.models.user import User
from bot.services import top_service
from html import escape

router = Router()
TITLES = {"balance": "по балансу", "mined": "по намайненному", "referrals": "по рефералам"}
MEDALS = ["🥇", "🥈", "🥉"]


async def top_text(s: AsyncSession, user: User, kind: str) -> str:
    rows = await top_service.top(s, kind, 10)
    lines = [f"🏆 <b>Топ {TITLES[kind]}</b>\n"]
    for r in rows:
        mark = MEDALS[r["rank"] - 1] if r["rank"] <= 3 else f"{r['rank']}."
        me = " ← вы" if r["user_id"] == user.id else ""
        lines.append(f"{mark} {escape(r['name'])} — <b>{fmt(r['value'])}</b>{me}")
    if not rows:
        lines.append("Пока пусто")
    lines.append(f"\nВаше место: <b>#{await top_service.rank(s, user, kind)}</b>")
    return "\n".join(lines)


@router.callback_query(F.data == "menu:top")
async def cb_top(call: CallbackQuery, user: User, session: AsyncSession) -> None:
    await call.message.answer(await top_text(session, user, "balance"), reply_markup=top_tabs())
    await call.answer()


@router.callback_query(F.data.startswith("top:"))
async def cb_top_tab(call: CallbackQuery, user: User, session: AsyncSession) -> None:
    kind = call.data.split(":")[1]
    if kind not in TITLES:
        return await call.answer()
    try:
        await call.message.edit_text(await top_text(session, user, kind), reply_markup=top_tabs())
    except Exception:
        pass
    await call.answer()


@router.message(Command("top"))
async def msg_top(message: Message, user: User, session: AsyncSession) -> None:
    await message.answer(await top_text(session, user, "balance"), reply_markup=top_tabs())
