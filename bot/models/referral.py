from datetime import datetime

from sqlalchemy import BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from bot.models.base import Base, utcnow


class Referral(Base):
    __tablename__ = "referrals"

    id: Mapped[int] = mapped_column(primary_key=True)
    inviter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    invitee_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    earned: Mapped[int] = mapped_column(BigInteger, default=0)   # сколько монет принёс пригласившему
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
