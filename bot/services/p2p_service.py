"""P2P: обмен монет на ёлочные шары между игроками. Активы продавца/покупателя замораживаются в эскроу."""
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.base import utcnow
from bot.models.p2p import P2POrder
from bot.models.user import User
from bot.repositories import wallet_repo
from bot.services.errors import GameError

MAX_OPEN_PER_USER = 5
LIMIT = 10**9


def _dto(o: P2POrder, u: User, me_id: int) -> dict:
    return {"id": o.id, "side": o.side, "amount": o.amount, "price": o.price, "status": o.status,
            "owner": u.first_name, "owner_username": u.username, "mine": o.user_id == me_id,
            "created_at": o.created_at.isoformat() + "Z"}


async def list_orders(s: AsyncSession, user: User, side: str | None = None, mine: bool = False) -> list[dict]:
    q = select(P2POrder, User).join(User, User.id == P2POrder.user_id)
    q = q.where(P2POrder.user_id == user.id) if mine else q.where(P2POrder.status == "open")
    if side in ("sell", "buy"):
        q = q.where(P2POrder.side == side)
    rows = (await s.execute(q.order_by(P2POrder.id.desc()).limit(100))).all()
    return [_dto(o, u, user.id) for o, u in rows]


async def create(s: AsyncSession, user: User, side: str, amount: int, price: int) -> dict:
    if side not in ("sell", "buy"):
        raise GameError("Неверный тип ордера")
    if not (1 <= amount <= LIMIT and 1 <= price <= LIMIT):
        raise GameError("Неверная сумма или цена")
    open_cnt = (await s.execute(select(func.count(P2POrder.id)).where(P2POrder.user_id == user.id, P2POrder.status == "open"))).scalar_one()
    if open_cnt >= MAX_OPEN_PER_USER:
        raise GameError(f"Не больше {MAX_OPEN_PER_USER} открытых ордеров")
    if side == "sell":
        ok = await wallet_repo.debit(s, user.id, amount, "p2p_escrow", "Эскроу: продажа монет")
    else:
        ok = await wallet_repo.debit(s, user.id, price, "p2p_escrow", "Эскроу: покупка монет", currency="gem")
    if not ok:
        raise GameError("Недостаточно средств для ордера")
    order = P2POrder(user_id=user.id, side=side, amount=amount, price=price)
    s.add(order)
    await s.flush()
    return _dto(order, user, user.id)


async def accept(s: AsyncSession, user: User, order_id: int) -> None:
    # атомарно «занимаем» ордер: второй принявший получит rowcount=0
    res = await s.execute(update(P2POrder).where(P2POrder.id == order_id, P2POrder.status == "open", P2POrder.user_id != user.id)
                          .values(status="done", counterparty_id=user.id, closed_at=utcnow()))
    if res.rowcount != 1:
        raise GameError("Ордер недоступен")
    o = (await s.execute(select(P2POrder).where(P2POrder.id == order_id))).scalar_one()
    if o.side == "sell":   # принявший покупает монеты за шары
        if not await wallet_repo.debit(s, user.id, o.price, "p2p_buy", f"Ордер #{o.id}", currency="gem"):
            raise GameError("Недостаточно ёлочных шаров")
        await wallet_repo.credit(s, o.user_id, o.price, "p2p_sell", f"Ордер #{o.id}", currency="gem")
        await wallet_repo.credit(s, user.id, o.amount, "p2p_buy", f"Ордер #{o.id}")
    else:                  # принявший продаёт монеты за шары из эскроу
        if not await wallet_repo.debit(s, user.id, o.amount, "p2p_sell", f"Ордер #{o.id}"):
            raise GameError("Недостаточно монет")
        await wallet_repo.credit(s, o.user_id, o.amount, "p2p_buy", f"Ордер #{o.id}")
        await wallet_repo.credit(s, user.id, o.price, "p2p_sell", f"Ордер #{o.id}", currency="gem")


async def cancel(s: AsyncSession, user: User, order_id: int) -> None:
    res = await s.execute(update(P2POrder).where(P2POrder.id == order_id, P2POrder.user_id == user.id, P2POrder.status == "open")
                          .values(status="cancelled", closed_at=utcnow()))
    if res.rowcount != 1:
        raise GameError("Ордер нельзя отменить")
    o = (await s.execute(select(P2POrder).where(P2POrder.id == order_id))).scalar_one()
    if o.side == "sell":
        await wallet_repo.credit(s, user.id, o.amount, "p2p_refund", f"Отмена #{o.id}")
    else:
        await wallet_repo.credit(s, user.id, o.price, "p2p_refund", f"Отмена #{o.id}", currency="gem")
