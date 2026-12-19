from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.deps import current_user
from bot.api.limiter import limiter
from bot.db import get_session
from bot.models.user import User
from bot.services import p2p_service

router = APIRouter(prefix="/p2p")


class OrderIn(BaseModel):
    side: str
    amount: int
    price: int


@router.get("/orders")
async def orders(side: str | None = None, mine: bool = False, user: User = Depends(current_user),
                 s: AsyncSession = Depends(get_session)) -> dict:
    return {"items": await p2p_service.list_orders(s, user, side, mine)}


@router.post("/orders")
@limiter.limit("20/minute")
async def create(request: Request, body: OrderIn, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await p2p_service.create(s, user, body.side, body.amount, body.price)


@router.post("/orders/{order_id}/accept")
@limiter.limit("20/minute")
async def accept(request: Request, order_id: int, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    await p2p_service.accept(s, user, order_id)
    return {"ok": True}


@router.post("/orders/{order_id}/cancel")
@limiter.limit("20/minute")
async def cancel(request: Request, order_id: int, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    await p2p_service.cancel(s, user, order_id)
    return {"ok": True}
