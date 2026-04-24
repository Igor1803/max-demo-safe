from datetime import datetime

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    demo_mode: bool = True
    demo_expires_at: datetime
    demo_max_dialogs_per_day: int = 10
    demo_require_whitelist: bool = True
    demo_allowed_chat_ids: str = ""

    max_bot_token: str
    max_api_base_url: str = "https://platform-api.max.ru"
    max_webhook_secret: str = ""

    def allowed_chat_ids(self) -> set[str]:
        return {item.strip() for item in self.demo_allowed_chat_ids.split(",") if item.strip()}


settings = Settings()
