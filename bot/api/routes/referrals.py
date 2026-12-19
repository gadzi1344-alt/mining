from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.deps import current_user
from bot.db import get_session
from bot.models.user import User
from bot.services import referral_service

router = APIRouter()


@router.get("/referrals")
async def referrals(user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await referral_service.overview(s, user)
