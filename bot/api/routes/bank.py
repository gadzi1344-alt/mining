from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.deps import current_user
from bot.api.limiter import limiter
from bot.db import get_session
from bot.models.user import User
from bot.services import bank_service

router = APIRouter(prefix="/bank")


class AmountIn(BaseModel):
    amount: int


@router.get("/transactions")
async def transactions(user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await bank_service.overview(s, user.id)


@router.post("/deposit")
@limiter.limit("30/minute")
async def deposit(request: Request, body: AmountIn, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    await bank_service.deposit(s, user.id, body.amount)
    return {"ok": True}


@router.post("/withdraw")
@limiter.limit("30/minute")
async def withdraw(request: Request, body: AmountIn, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    await bank_service.withdraw(s, user.id, body.amount)
    return {"ok": True}
