from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.referral import Referral
from bot.models.user import User
from bot.models.wallet import Wallet

TYPES = ("balance", "mined", "referrals")


def _value_expr(kind: str):
    if kind == "balance":
        return Wallet.balance + Wallet.vault
    if kind == "mined":
        return User.total_mined
    return func.count(Referral.id)


async def top(s: AsyncSession, kind: str, limit: int = 50) -> list[dict]:
    if kind == "balance":
        q = select(User, (Wallet.balance + Wallet.vault).label("v")).join(Wallet, Wallet.user_id == User.id)
    elif kind == "mined":
        q = select(User, User.total_mined.label("v"))
    else:
        q = select(User, func.count(Referral.id).label("v")).join(Referral, Referral.inviter_id == User.id).group_by(User.id)
    q = q.where(User.is_banned.is_(False)).order_by(func.coalesce(q.selected_columns.v, 0).desc(), User.id).limit(limit)
    rows = (await s.execute(q)).all()
    return [{"rank": i + 1, "user_id": u.id, "name": u.first_name, "username": u.username, "photo_url": u.photo_url, "value": int(v or 0)}
            for i, (u, v) in enumerate(rows)]


async def my_value(s: AsyncSession, user: User, kind: str) -> int:
    if kind == "balance":
        w = (await s.execute(select(Wallet).where(Wallet.user_id == user.id).execution_options(populate_existing=True))).scalar_one()
        return w.balance + w.vault
    if kind == "mined":
        return user.total_mined
    return (await s.execute(select(func.count(Referral.id)).where(Referral.inviter_id == user.id))).scalar_one()


async def rank(s: AsyncSession, user: User, kind: str) -> int:
    """Место = 1 + число игроков, у которых значение строго больше."""
    mine = await my_value(s, user, kind)
    if kind == "balance":
        q = select(func.count(User.id)).join(Wallet, Wallet.user_id == User.id).where(User.is_banned.is_(False), (Wallet.balance + Wallet.vault) > mine)
    elif kind == "mined":
        q = select(func.count(User.id)).where(User.is_banned.is_(False), User.total_mined > mine)
    else:
        sub = select(Referral.inviter_id).group_by(Referral.inviter_id).having(func.count(Referral.id) > mine).subquery()
        q = select(func.count()).select_from(sub)
    return (await s.execute(q)).scalar_one() + 1
