from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.models.base import utcnow
from bot.models.user import User
from bot.models.wallet import Wallet


async def get_by_tg(s: AsyncSession, telegram_id: int) -> User | None:
    return (await s.execute(select(User).where(User.telegram_id == telegram_id))).scalar_one_or_none()


async def get_by_id(s: AsyncSession, user_id: int) -> User | None:
    return (await s.execute(select(User).where(User.id == user_id))).scalar_one_or_none()


async def create(s: AsyncSession, telegram_id: int, username: str | None, first_name: str,
                 photo_url: str | None, inviter_id: int | None) -> User:
    user = User(telegram_id=telegram_id, username=username, first_name=first_name,
                photo_url=photo_url, referrer_id=inviter_id)
    s.add(user)
    await s.flush()
    s.add(Wallet(user_id=user.id, balance=settings.start_balance, gems=settings.start_gems,
                 vault=0, vault_updated_at=utcnow()))
    await s.flush()
    return user


async def count_users(s: AsyncSession) -> int:
    return (await s.execute(select(func.count(User.id)))).scalar_one()
