"""Атомарные операции с кошельком. Все списания — одним UPDATE с условием (нет двойной траты)."""
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.base import utcnow
from bot.models.wallet import Transaction, Wallet

_COLUMN = {"coin": "balance", "gem": "gems"}


async def get_wallet(s: AsyncSession, user_id: int) -> Wallet:
    res = await s.execute(select(Wallet).where(Wallet.user_id == user_id).execution_options(populate_existing=True))
    return res.scalar_one()


def _add_tx(s: AsyncSession, user_id: int, tx_type: str, amount: int, currency: str, note: str) -> None:
    s.add(Transaction(user_id=user_id, type=tx_type, amount=amount, currency=currency, note=note[:255], created_at=utcnow()))


async def credit(s: AsyncSession, user_id: int, amount: int, tx_type: str, note: str = "", currency: str = "coin") -> None:
    if amount <= 0:
        return
    col = getattr(Wallet, _COLUMN[currency])
    await s.execute(update(Wallet).where(Wallet.user_id == user_id).values({_COLUMN[currency]: col + amount}))
    _add_tx(s, user_id, tx_type, amount, currency, note)


async def debit(s: AsyncSession, user_id: int, amount: int, tx_type: str, note: str = "", currency: str = "coin") -> bool:
    """Списывает amount. False — если средств не хватило."""
    if amount <= 0:
        return False
    col = getattr(Wallet, _COLUMN[currency])
    res = await s.execute(
        update(Wallet).where(Wallet.user_id == user_id, col >= amount).values({_COLUMN[currency]: col - amount})
    )
    if res.rowcount != 1:
        return False
    _add_tx(s, user_id, tx_type, -amount, currency, note)
    return True
