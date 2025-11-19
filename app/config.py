import os
from functools import lru_cache
from pathlib import Path


class Settings:
    def __init__(self) -> None:
        self.webhook_secret: str | None = os.getenv("WEBHOOK_SECRET") or None

        # Default to a local, writable path for dev; Docker overrides via DATABASE_PATH.
        db_path_env = os.getenv("DATABASE_PATH")
        if db_path_env:
            self.database_path = Path(db_path_env)
        else:
            self.database_path = Path("data") / "webhooks.db"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
