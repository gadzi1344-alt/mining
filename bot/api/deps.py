"""Зависимости FastAPI: каждый запрос проверяется и по JWT, и по initData."""
from fastapi import Depends, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.security import decode_jwt, validate_init_data
from bot.db import get_session
from bot.models.user import User
from bot.repositories import user_repo


async def current_user(
    authorization: str = Header(default=""),
    x_init_data: str = Header(default=""),
    session: AsyncSession = Depends(get_session),
) -> User:
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "Требуется авторизация")
    claims = decode_jwt(authorization[7:])
    init = validate_init_data(x_init_data)               # HMAC на каждом запросе
    if int(init["user"]["id"]) != int(claims["tg"]):
        raise HTTPException(401, "Несовпадение пользователя")
    user = await user_repo.get_by_id(session, int(claims["sub"]))
    if not user:
        raise HTTPException(401, "Пользователь не найден")
    if user.is_banned:
        raise HTTPException(403, "Аккаунт заблокирован")
    return user
