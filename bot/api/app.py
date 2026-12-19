"""FastAPI: API для WebApp + раздача собранной статики."""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from bot.api.limiter import limiter
from bot.api.routes import auth, bank, devices, me, mining, p2p, promo, referrals, top
from bot.services.errors import GameError

STATIC_DIR = Path(__file__).resolve().parents[2] / "static"


def create_app() -> FastAPI:
    app = FastAPI(title="New Year Mining", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    @app.exception_handler(GameError)
    async def game_error(_: Request, exc: GameError) -> JSONResponse:
        return JSONResponse({"detail": exc.message}, status_code=exc.status)

    for r in (auth, me, mining, devices, bank, p2p, top, referrals, promo):
        app.include_router(r.router, prefix="/api")

    @app.get("/health")
    async def health() -> dict:
        return {"ok": True}

    if (STATIC_DIR / "assets").exists():
        app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str) -> FileResponse:
        f = (STATIC_DIR / path).resolve()
        if path and f.is_file() and STATIC_DIR in f.parents:
            return FileResponse(f)
        return FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-store"})

    return app
