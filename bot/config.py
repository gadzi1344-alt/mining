"""Настройки приложения (читаются из .env и переменных окружения)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str
    bot_username: str = ""
    admin_ids: str = ""
    webapp_url: str = ""
    telegram_proxy: str = ""   # например http://127.0.0.1:10809 или socks5://127.0.0.1:1080
    jwt_secret: str = "change-me"
    jwt_ttl_minutes: int = 60
    initdata_max_age: int = 86400
    database_url: str = "sqlite+aiosqlite:///./data.db"
    port: int = 8000

    referral_bonus_inviter: int = 100
    referral_bonus_invitee: int = 50
    referral_percent: int = 5          # % от награды реферала уходит пригласившему
    mining_session_seconds: int = 3600
    mining_min_click_interval_ms: int = 80
    start_balance: int = 250
    start_gems: int = 50
    base_rate_per_hour: int = 120
    tap_reward: int = 1

    @property
    def admin_id_list(self) -> list[int]:
        return [int(x) for x in self.admin_ids.replace(" ", "").split(",") if x.strip().lstrip("-").isdigit()]


settings = Settings()  # type: ignore[call-arg]
