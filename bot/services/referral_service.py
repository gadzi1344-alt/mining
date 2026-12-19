from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.models.referral import Referral
from bot.models.user import User
from bot.repositories import wallet_repo


def ref_link(user: User) -> str:
    return f"https://t.me/{settings.bot_username}?start=ref_{user.id}"


async def reward_signup(s: AsyncSession, inviter: User, invitee: User) -> None:
    """Бонус обоим при регистрации по ссылке."""
    s.add(Referral(inviter_id=inviter.id, invitee_id=invitee.id, earned=settings.referral_bonus_inviter))
    await wallet_repo.credit(s, inviter.id, settings.referral_bonus_inviter, "referral", f"Приглашён {invitee.first_name}")
    await wallet_repo.credit(s, invitee.id, settings.referral_bonus_invitee, "referral", "Бонус за регистрацию по ссылке")


async def share_from_mining(s: AsyncSession, user: User, reward: int) -> None:
    """Процент от награды реферала уходит пригласившему."""
    if not user.referrer_id:
        return
    share = reward * settings.referral_percent // 100
    if share <= 0:
        return
    await wallet_repo.credit(s, user.referrer_id, share, "referral", f"{settings.referral_percent}% от майнинга {user.first_name}")
    await s.execute(update(Referral).where(Referral.invitee_id == user.id).values(earned=Referral.earned + share))


async def overview(s: AsyncSession, user: User) -> dict:
    rows = (await s.execute(
        select(Referral, User).join(User, User.id == Referral.invitee_id)
        .where(Referral.inviter_id == user.id).order_by(Referral.id.desc()).limit(100)
    )).all()
    total = (await s.execute(select(func.coalesce(func.sum(Referral.earned), 0)).where(Referral.inviter_id == user.id))).scalar_one()
    return {
        "link": ref_link(user),
        "count": len(rows),
        "earned": int(total),
        "bonus_inviter": settings.referral_bonus_inviter,
        "percent": settings.referral_percent,
        "items": [{"name": u.first_name, "username": u.username, "earned": r.earned, "created_at": r.created_at.isoformat() + "Z"} for r, u in rows],
    }


async def count(s: AsyncSession, user_id: int) -> int:
    return (await s.execute(select(func.count(Referral.id)).where(Referral.inviter_id == user_id))).scalar_one()
