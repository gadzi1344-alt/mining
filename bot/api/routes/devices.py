from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.deps import current_user
from bot.api.limiter import limiter
from bot.db import get_session
from bot.models.user import User
from bot.services import mining_service

router = APIRouter(prefix="/devices")


class BuyIn(BaseModel):
    code: str


@router.get("")
async def devices(user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return {"devices": await mining_service.list_devices(s, user), "rate": await mining_service.current_rate(s, user)}


@router.post("/buy")
@limiter.limit("30/minute")
async def buy(request: Request, body: BuyIn, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await mining_service.buy_device(s, user, body.code)
