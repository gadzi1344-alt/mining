from datetime import timedelta

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.base import utcnow
from bot.models.promo import PromoActivation, PromoCode
from bot.models.user import User
from bot.repositories import wallet_repo
from bot.services import mining_service
from bot.services.catalog import CATALOG
from bot.services.errors import GameError

KINDS = ("coins", "gems", "boost", "device")


async def create(s: AsyncSession, code: str, kind: str, value: int, max_uses: int, extra: str | None = None) -> PromoCode:
    code = code.strip().upper()
    if kind not in KINDS:
        raise GameError(f"Тип промокода: {', '.join(KINDS)}")
    if (await s.execute(select(PromoCode).where(PromoCode.code == code))).scalar_one_or_none():
        raise GameError("Такой код уже существует")
    p = PromoCode(code=code, kind=kind, value=value, max_uses=max_uses)
    if kind == "device":
        if extra not in CATALOG:
            raise GameError(f"Укажи устройство: {', '.join(CATALOG)}")
        p.device_code = extra
    if kind == "boost":
        p.hours = int(extra) if extra and extra.isdigit() else 1
    s.add(p)
    await s.flush()
    return p


async def activate(s: AsyncSession, user: User, code: str) -> str:
    code = code.strip().upper()
    p = (await s.execute(select(PromoCode).where(PromoCode.code == code, PromoCode.active.is_(True)))).scalar_one_or_none()
    if not p:
        raise GameError("Промокод не найден")
    if (await s.execute(select(PromoActivation).where(PromoActivation.user_id == user.id, PromoActivation.promo_id == p.id))).scalar_one_or_none():
        raise GameError("Вы уже активировали этот промокод")
    res = await s.execute(update(PromoCode).where(PromoCode.id == p.id, PromoCode.used < PromoCode.max_uses).values(used=PromoCode.used + 1))
    if res.rowcount != 1:
        raise GameError("Промокод закончился")
    s.add(PromoActivation(user_id=user.id, promo_id=p.id))
    try:
        await s.flush()
    except IntegrityError:
        raise GameError("Вы уже активировали этот промокод")

    if p.kind == "coins":
        await wallet_repo.credit(s, user.id, p.value, "promo", f"Промокод {p.code}")
        return f"+{p.value} монет"
    if p.kind == "gems":
        await wallet_repo.credit(s, user.id, p.value, "promo", f"Промокод {p.code}", currency="gem")
        return f"+{p.value} ёлочных шаров"
    if p.kind == "boost":
        user.boost_percent = p.value
        user.boost_until = utcnow() + timedelta(hours=p.hours)
        return f"Буст +{p.value}% на {p.hours} ч"
    level = await mining_service.add_device_level(s, user.id, p.device_code or "")
    return f"Устройство «{CATALOG[p.device_code].name}» — уровень {level}"


async def history(s: AsyncSession, user: User) -> list[dict]:
    rows = (await s.execute(select(PromoActivation, PromoCode).join(PromoCode, PromoCode.id == PromoActivation.promo_id)
                            .where(PromoActivation.user_id == user.id).order_by(PromoActivation.id.desc()).limit(50))).all()
    return [{"code": p.code, "kind": p.kind, "value": p.value, "created_at": a.created_at.isoformat() + "Z"} for a, p in rows]
