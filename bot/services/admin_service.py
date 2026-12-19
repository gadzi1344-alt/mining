from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.base import utcnow
from bot.models.mining import MiningSession
from bot.models.user import User
from bot.models.wallet import Wallet
from bot.repositories import user_repo, wallet_repo
from bot.services.errors import GameError


async def stats(s: AsyncSession) -> dict:
    users = await user_repo.count_users(s)
    coins = (await s.execute(select(func.coalesce(func.sum(Wallet.balance + Wallet.vault), 0)))).scalar_one()
    mined = (await s.execute(select(func.coalesce(func.sum(User.total_mined), 0)))).scalar_one()
    running = (await s.execute(select(func.count(MiningSession.id)).where(MiningSession.claimed.is_(False), MiningSession.ends_at > utcnow()))).scalar_one()
    banned = (await s.execute(select(func.count(User.id)).where(User.is_banned.is_(True)))).scalar_one()
    return {"users": users, "coins": int(coins), "mined": int(mined), "running": running, "banned": banned}


async def give(s: AsyncSession, telegram_id: int, amount: int) -> str:
    u = await user_repo.get_by_tg(s, telegram_id)
    if not u:
        raise GameError("Пользователь не найден")
    if amount >= 0:
        await wallet_repo.credit(s, u.id, amount, "admin", "Выдача админом")
    elif not await wallet_repo.debit(s, u.id, -amount, "admin", "Списание админом"):
        raise GameError("У пользователя недостаточно монет")
    return u.first_name


async def set_ban(s: AsyncSession, telegram_id: int, banned: bool) -> str:
    res = await s.execute(update(User).where(User.telegram_id == telegram_id).values(is_banned=banned))
    if res.rowcount != 1:
        raise GameError("Пользователь не найден")
    return str(telegram_id)


async def all_telegram_ids(s: AsyncSession) -> list[int]:
    return list((await s.execute(select(User.telegram_id).where(User.is_banned.is_(False)))).scalars())
