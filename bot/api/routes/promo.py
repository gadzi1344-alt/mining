from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.deps import current_user
from bot.api.limiter import limiter
from bot.db import get_session
from bot.models.user import User
from bot.services import promo_service

router = APIRouter(prefix="/promo")


class PromoIn(BaseModel):
    code: str


@router.post("/activate")
@limiter.limit("10/minute")
async def activate(request: Request, body: PromoIn, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return {"message": await promo_service.activate(s, user, body.code)}


@router.get("/history")
async def history(user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return {"items": await promo_service.history(s, user)}
