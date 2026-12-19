from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.deps import current_user
from bot.api.limiter import limiter
from bot.db import get_session
from bot.models.user import User
from bot.services import mining_service

router = APIRouter(prefix="/mining")


@router.get("/status")
async def status(user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await mining_service.status(s, user)


@router.post("/start")
@limiter.limit("10/minute")
async def start(request: Request, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await mining_service.start(s, user)


@router.post("/tap")
@limiter.limit("15/second")
async def tap(request: Request, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await mining_service.tap(s, user)


@router.post("/claim")
@limiter.limit("10/minute")
async def claim(request: Request, user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await mining_service.claim(s, user)
