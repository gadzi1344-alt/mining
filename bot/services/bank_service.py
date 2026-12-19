"""Банк: вклад с процентами (начисляются лениво, по серверному времени)."""
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.base import utcnow
from bot.models.wallet import Transaction, Wallet
from bot.repositories import wallet_repo
from bot.services.errors import GameError

DAILY_INTEREST_PERCENT = 2.0


async def accrue(s: AsyncSession, user_id: int) -> None:
    w = await wallet_repo.get_wallet(s, user_id)
    now = utcnow()
    if w.vault <= 0:
        await s.execute(update(Wallet).where(Wallet.user_id == user_id).values(vault_updated_at=now))
        return
    elapsed = (now - w.vault_updated_at).total_seconds()
    interest = int(w.vault * DAILY_INTEREST_PERCENT * elapsed / (100 * 86400))
    if interest > 0:  # если меньше монеты — не сдвигаем время, чтобы дробь не терялась
        await s.execute(update(Wallet).where(Wallet.user_id == user_id).values(vault=Wallet.vault + interest, vault_updated_at=now))
        s.add(Transaction(user_id=user_id, type="interest", amount=interest, currency="coin", note="Проценты по вкладу", created_at=now))


def _check(amount: int) -> None:
    if not isinstance(amount, int) or amount <= 0:
        raise GameError("Введите сумму больше нуля")
    if amount > 10**12:
        raise GameError("Слишком большая сумма")


async def deposit(s: AsyncSession, user_id: int, amount: int) -> None:
    _check(amount)
    await accrue(s, user_id)
    res = await s.execute(update(Wallet).where(Wallet.user_id == user_id, Wallet.balance >= amount)
                          .values(balance=Wallet.balance - amount, vault=Wallet.vault + amount, vault_updated_at=utcnow()))
    if res.rowcount != 1:
        raise GameError("Недостаточно монет")
    s.add(Transaction(user_id=user_id, type="deposit", amount=-amount, currency="coin", note="Вклад", created_at=utcnow()))


async def withdraw(s: AsyncSession, user_id: int, amount: int) -> None:
    _check(amount)
    await accrue(s, user_id)
    res = await s.execute(update(Wallet).where(Wallet.user_id == user_id, Wallet.vault >= amount)
                          .values(balance=Wallet.balance + amount, vault=Wallet.vault - amount))
    if res.rowcount != 1:
        raise GameError("На вкладе недостаточно монет")
    s.add(Transaction(user_id=user_id, type="withdraw", amount=amount, currency="coin", note="Снятие со вклада", created_at=utcnow()))


async def overview(s: AsyncSession, user_id: int) -> dict:
    await accrue(s, user_id)
    w = await wallet_repo.get_wallet(s, user_id)
    rows = (await s.execute(select(Transaction).where(Transaction.user_id == user_id).order_by(Transaction.id.desc()).limit(50))).scalars()
    return {
        "balance": w.balance, "gems": w.gems, "vault": w.vault, "interest_percent": DAILY_INTEREST_PERCENT,
        "items": [{"id": t.id, "type": t.type, "amount": t.amount, "currency": t.currency, "note": t.note,
                   "created_at": t.created_at.isoformat() + "Z"} for t in rows],
    }
