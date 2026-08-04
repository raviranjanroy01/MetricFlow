import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_data_dir: Path = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "MetricFlow"
    database_url: str | None = None
    secret_key: str = "local-development-secret-change-me"
    access_token_expire_minutes: int = 60
    google_client_id: str | None = None
    google_client_secret: str | None = None
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent / ".env",
        extra="ignore"
    )


settings = Settings()
settings.app_data_dir.mkdir(parents=True, exist_ok=True)
if not settings.database_url:
    settings.database_url = f"sqlite:///{settings.app_data_dir / 'metricflow.db'}"
