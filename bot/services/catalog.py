"""Каталог устройств (серверная конфигурация экономики)."""
from dataclasses import dataclass

MAX_LEVEL = 10


@dataclass(frozen=True)
class DeviceDef:
    code: str
    name: str
    kind: str       # phone | laptop | server | farm
    price: int
    rate: int       # монет/час на 1 уровень
    desc: str


CATALOG: dict[str, DeviceDef] = {
    d.code: d
    for d in [
        DeviceDef("phone", "Снежный смартфон", "phone", 500, 40, "Майнит прямо в кармане"),
        DeviceDef("laptop", "Ноутбук Деда Мороза", "laptop", 2500, 220, "Тёплый и тихий"),
        DeviceDef("server", "Северный сервер", "server", 12000, 1100, "Работает даже в метель"),
        DeviceDef("farm", "Ферма Снегурочки", "farm", 60000, 6000, "Целый зал видеокарт"),
    ]
}


def upgrade_price(d: DeviceDef, owned_level: int) -> int:
    """Цена следующего уровня (owned_level=0 — первая покупка)."""
    return int(d.price * (1.7 ** owned_level))
