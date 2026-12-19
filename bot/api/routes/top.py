from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.deps import current_user
from bot.db import get_session
from bot.models.user import User
from bot.services import top_service

router = APIRouter()


@router.get("/top")
async def top(type: str = "balance", user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    if type not in top_service.TYPES:
        raise HTTPException(400, "Неверный тип рейтинга")
    return {
        "items": await top_service.top(s, type),
        "me": {"rank": await top_service.rank(s, user, type), "value": await top_service.my_value(s, user, type), "user_id": user.id},
    }
