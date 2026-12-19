"""Майнинг. Все награды считаются на сервере по серверному времени."""
from datetime import timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.models.base import utcnow
from bot.models.mining import MiningSession, UserDevice
from bot.models.user import User
from bot.repositories import wallet_repo
from bot.services import referral_service
from bot.services.catalog import CATALOG, MAX_LEVEL, upgrade_price
from bot.services.errors import GameError

MAX_TAPS_PER_SESSION = 3000


def _iso(dt) -> str | None:
    return dt.isoformat() + "Z" if dt else None


async def user_devices(s: AsyncSession, user_id: int) -> list[UserDevice]:
    return list((await s.execute(select(UserDevice).where(UserDevice.user_id == user_id))).scalars())


async def current_rate(s: AsyncSession, user: User) -> int:
    """Хешрейт (монет/час): база + устройства, с учётом активного буста."""
    devices = await user_devices(s, user.id)
    total = settings.base_rate_per_hour + sum(CATALOG[d.device_code].rate * d.level for d in devices if d.device_code in CATALOG)
    if user.boost_until and user.boost_until > utcnow():
        total = total * (100 + user.boost_percent) // 100
    return total


async def _active_session(s: AsyncSession, user_id: int) -> MiningSession | None:
    q = select(MiningSession).where(MiningSession.user_id == user_id, MiningSession.claimed.is_(False)).order_by(MiningSession.id.desc()).limit(1)
    return (await s.execute(q.execution_options(populate_existing=True))).scalar_one_or_none()


async def status(s: AsyncSession, user: User) -> dict:
    now = utcnow()
    sess = await _active_session(s, user.id)
    rate = await current_rate(s, user)
    state, remaining = "idle", 0
    if sess:
        remaining = max(0, int((sess.ends_at - now).total_seconds()))
        state = "ready" if remaining == 0 else "running"
    return {
        "state": state,
        "rate": rate,
        "duration": settings.mining_session_seconds,
        "remaining": remaining,
        "started_at": _iso(sess.started_at) if sess else None,
        "ends_at": _iso(sess.ends_at) if sess else None,
        "reward": sess.reward if sess else rate * settings.mining_session_seconds // 3600,
        "taps": sess.taps if sess else 0,
        "tap_reward": settings.tap_reward,
        "boost_percent": user.boost_percent if user.boost_until and user.boost_until > now else 0,
        "server_time": _iso(now),
    }


async def start(s: AsyncSession, user: User) -> dict:
    sess = await _active_session(s, user.id)
    if sess:
        raise GameError("Сессия уже идёт" if sess.ends_at > utcnow() else "Сначала забери награду")
    rate = await current_rate(s, user)
    now = utcnow()
    dur = settings.mining_session_seconds
    s.add(MiningSession(user_id=user.id, started_at=now, ends_at=now + timedelta(seconds=dur),
                        rate=rate, reward=rate * dur // 3600))
    await s.flush()
    return await status(s, user)


async def tap(s: AsyncSession, user: User) -> dict:
    """Клик по монете: маленькая награда, антифрод — серверный интервал и лимит за сессию."""
    now = utcnow()
    sess = await _active_session(s, user.id)
    if not sess or sess.ends_at <= now:
        raise GameError("Сначала запусти майнинг", 400)
    if sess.taps >= MAX_TAPS_PER_SESSION:
        raise GameError("Лимит кликов за сессию достигнут", 429)
    if sess.last_tap_at and (now - sess.last_tap_at).total_seconds() * 1000 < settings.mining_min_click_interval_ms:
        raise GameError("Слишком быстро", 429)
    # атомарно: сработает только если никто не успел изменить taps
    new_taps = sess.taps + 1
    res = await s.execute(update(MiningSession).where(MiningSession.id == sess.id, MiningSession.taps == sess.taps)
                          .values(taps=new_taps, last_tap_at=now))
    if res.rowcount != 1:
        raise GameError("Слишком быстро", 429)
    reward = settings.tap_reward
    await wallet_repo.credit(s, user.id, reward, "tap", "Клик")
    await s.execute(update(User).where(User.id == user.id).values(total_mined=User.total_mined + reward))
    return {"reward": reward, "taps": new_taps}


async def claim(s: AsyncSession, user: User) -> dict:
    sess = await _active_session(s, user.id)
    if not sess:
        raise GameError("Нет активной сессии")
    if sess.ends_at > utcnow():
        raise GameError("Майнинг ещё идёт")
    res = await s.execute(update(MiningSession).where(MiningSession.id == sess.id, MiningSession.claimed.is_(False)).values(claimed=True))
    if res.rowcount != 1:
        raise GameError("Награда уже получена")
    await wallet_repo.credit(s, user.id, sess.reward, "mining", "Награда за майнинг")
    await wallet_repo.credit(s, user.id, 1, "mining", "Ёлочный шар за сессию", currency="gem")
    await s.execute(update(User).where(User.id == user.id).values(total_mined=User.total_mined + sess.reward))
    await referral_service.share_from_mining(s, user, sess.reward)
    return {"reward": sess.reward, "gems": 1}


# ---------- Устройства ----------
async def list_devices(s: AsyncSession, user: User) -> list[dict]:
    owned = {d.device_code: d.level for d in await user_devices(s, user.id)}
    out = []
    for d in CATALOG.values():
        lvl = owned.get(d.code, 0)
        out.append({
            "code": d.code, "name": d.name, "kind": d.kind, "desc": d.desc,
            "level": lvl, "max_level": MAX_LEVEL, "rate": d.rate, "income": d.rate * lvl,
            "next_price": upgrade_price(d, lvl) if lvl < MAX_LEVEL else None,
        })
    return out


async def add_device_level(s: AsyncSession, user_id: int, code: str) -> int:
    """Добавляет уровень устройства (используется покупкой и промокодом). Возвращает новый уровень."""
    dev = (await s.execute(select(UserDevice).where(UserDevice.user_id == user_id, UserDevice.device_code == code))).scalar_one_or_none()
    if dev:
        if dev.level >= MAX_LEVEL:
            raise GameError("Достигнут максимальный уровень")
        dev.level += 1
        return dev.level
    s.add(UserDevice(user_id=user_id, device_code=code, level=1))
    await s.flush()
    return 1


async def buy_device(s: AsyncSession, user: User, code: str) -> dict:
    d = CATALOG.get(code)
    if not d:
        raise GameError("Такого устройства нет", 404)
    owned = {x.device_code: x.level for x in await user_devices(s, user.id)}.get(code, 0)
    if owned >= MAX_LEVEL:
        raise GameError("Достигнут максимальный уровень")
    price = upgrade_price(d, owned)
    if not await wallet_repo.debit(s, user.id, price, "buy_device", f"{d.name}: уровень {owned + 1}"):
        raise GameError("Недостаточно монет")
    level = await add_device_level(s, user.id, code)
    return {"code": code, "level": level, "price": price}
