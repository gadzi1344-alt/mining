from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.deps import current_user
from bot.db import get_session
from bot.models.user import User
from bot.repositories import wallet_repo
from bot.services import bank_service, mining_service, referral_service, top_service

router = APIRouter()


async def build_profile(s: AsyncSession, user: User) -> dict:
    await bank_service.accrue(s, user.id)
    w = await wallet_repo.get_wallet(s, user.id)
    devices = await mining_service.user_devices(s, user.id)
    return {
        "id": user.id, "telegram_id": user.telegram_id, "username": user.username, "first_name": user.first_name,
        "photo_url": user.photo_url, "created_at": user.created_at.isoformat() + "Z",
        "balance": w.balance, "gems": w.gems, "vault": w.vault,
        "total_mined": user.total_mined, "devices": sum(d.level for d in devices), "devices_kinds": len(devices),
        "referrals": await referral_service.count(s, user.id), "rank": await top_service.rank(s, user, "balance"),
        "ref_link": referral_service.ref_link(user),
    }


@router.get("/me")
async def me(user: User = Depends(current_user), s: AsyncSession = Depends(get_session)) -> dict:
    return await build_profile(s, user)
