"""Проверка Telegram initData (HMAC SHA256) и JWT-сессии."""
import hashlib
import hmac
import json
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl

import jwt
from fastapi import HTTPException

from bot.config import settings


def validate_init_data(init_data: str) -> dict:
    """Алгоритм Telegram: secret = HMAC('WebAppData', bot_token); hash = HMAC(secret, data_check_string)."""
    if not init_data:
        raise HTTPException(401, "Нет данных Telegram. Откройте приложение через бота")
    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True, strict_parsing=True))
    except ValueError:
        raise HTTPException(401, "Некорректные данные Telegram")
    received = pairs.pop("hash", None)
    if not received:
        raise HTTPException(401, "Некорректные данные Telegram")
    check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", settings.bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received):
        raise HTTPException(401, "Подпись Telegram не прошла проверку")
    try:
        age = time.time() - int(pairs.get("auth_date", "0"))
    except ValueError:
        raise HTTPException(401, "Некорректные данные Telegram")
    if age > settings.initdata_max_age:
        raise HTTPException(401, "Сессия устарела. Перезапустите приложение")
    try:
        pairs["user"] = json.loads(pairs.get("user", "{}"))
    except json.JSONDecodeError:
        raise HTTPException(401, "Некорректные данные Telegram")
    if "id" not in pairs["user"]:
        raise HTTPException(401, "Нет данных пользователя")
    return pairs


def create_jwt(user_id: int, telegram_id: int) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_ttl_minutes)
    return jwt.encode({"sub": str(user_id), "tg": telegram_id, "exp": exp}, settings.jwt_secret, algorithm="HS256")


def decode_jwt(token: str) -> dict:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Сессия истекла. Обновите приложение")
    except jwt.PyJWTError:
        raise HTTPException(401, "Неверный токен")
