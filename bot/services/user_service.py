from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.user import User
from bot.repositories import user_repo
from bot.services import referral_service


async def ensure_user(s: AsyncSession, telegram_id: int, username: str | None, first_name: str,
                      photo_url: str | None = None, ref_id: int | None = None) -> tuple[User, bool]:
    """Авторегистрация. Возвращает (user, создан_ли_сейчас)."""
    user = await user_repo.get_by_tg(s, telegram_id)
    if user:
        if (user.username, user.first_name) != (username, first_name) or (photo_url and photo_url != user.photo_url):
            user.username, user.first_name = username, first_name
            if photo_url:
                user.photo_url = photo_url
        return user, False

    inviter = await user_repo.get_by_id(s, ref_id) if ref_id else None
    if inviter and (inviter.telegram_id == telegram_id or inviter.is_banned):
        inviter = None
    user = await user_repo.create(s, telegram_id, username, first_name, photo_url, inviter.id if inviter else None)
    if inviter:
        await referral_service.reward_signup(s, inviter, user)
    return user, True
