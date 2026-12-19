from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from bot.api.limiter import limiter
from bot.api.security import create_jwt, validate_init_data
from bot.db import get_session
from bot.services import user_service

router = APIRouter()


class AuthIn(BaseModel):
    init_data: str


@router.post("/auth")
@limiter.limit("30/minute")
async def auth(request: Request, body: AuthIn, s: AsyncSession = Depends(get_session)) -> dict:
    data = validate_init_data(body.init_data)
    tg = data["user"]
    start = data.get("start_param", "")
    ref_id = int(start[4:]) if start.startswith("ref_") and start[4:].isdigit() else None
    user, created = await user_service.ensure_user(s, int(tg["id"]), tg.get("username"), tg.get("first_name", ""),
                                                   tg.get("photo_url"), ref_id)
    if user.is_banned:
        from fastapi import HTTPException
        raise HTTPException(403, "Аккаунт заблокирован")
    return {"token": create_jwt(user.id, user.telegram_id), "created": created}
