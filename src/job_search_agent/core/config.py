
"""Application configuration."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]

load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    """Central application settings."""

    app_name: str = "AI Job Search Agent"
    app_version: str = "0.1.0"
    environment: str = os.getenv("APP_ENV", "development")
    timezone: str = os.getenv("APP_TIMEZONE", "Europe/Istanbul")
    database_url: str = os.getenv("DATABASE_URL", "")


settings = Settings()
