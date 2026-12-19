from datetime import datetime

from sqlalchemy import BigInteger, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from bot.models.base import Base, utcnow


class MiningSession(Base):
    __tablename__ = "mining_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    started_at: Mapped[datetime] = mapped_column(default=utcnow)
    ends_at: Mapped[datetime]
    rate: Mapped[int]                                   # монет/час на момент старта
    reward: Mapped[int] = mapped_column(BigInteger)     # награда, посчитанная сервером
    claimed: Mapped[bool] = mapped_column(default=False)
    taps: Mapped[int] = mapped_column(default=0)
    last_tap_at: Mapped[datetime | None] = mapped_column(nullable=True)


class UserDevice(Base):
    __tablename__ = "user_devices"
    __table_args__ = (UniqueConstraint("user_id", "device_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    device_code: Mapped[str] = mapped_column(String(32))
    level: Mapped[int] = mapped_column(default=1)
