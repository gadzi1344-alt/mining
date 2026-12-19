from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address


def rate_key(request: Request) -> str:
    """Ключ лимита — пользователь (JWT уже проверен зависимостью), иначе IP (с учётом cloudflared)."""
    auth = request.headers.get("authorization", "")
    if auth:
        return auth[-40:]
    return request.headers.get("cf-connecting-ip") or get_remote_address(request)


limiter = Limiter(key_func=rate_key)
