from datetime import datetime, timezone

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def utcnow() -> datetime:
    """Наивное UTC-время (единый формат для SQLite и Postgres)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
