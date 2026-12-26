import os
from dataclasses import dataclass, field
from functools import lru_cache

from dotenv import load_dotenv


class ConfigurationError(ValueError):
    """The application is missing a required setting."""


@dataclass(frozen=True)
class Settings:
    google_api_key: str = field(repr=False)
    gemini_model: str
    host: str
    port: int

    def require_google_api_key(self) -> str:
        if not self.google_api_key:
            raise ConfigurationError("Set GOOGLE_API_KEY in your environment or .env.")
        return self.google_api_key


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv()
    try:
        port = int(os.getenv("APP_PORT", "8000"))
    except ValueError as exc:
        raise ConfigurationError("APP_PORT must be an integer from 1 to 65535.") from exc
    if not 1 <= port <= 65535:
        raise ConfigurationError("APP_PORT must be an integer from 1 to 65535.")

    return Settings(
        google_api_key=os.getenv("GOOGLE_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite").strip()
        or "gemini-2.5-flash-lite",
        host=os.getenv("APP_HOST", "127.0.0.1"),
        port=port,
    )
