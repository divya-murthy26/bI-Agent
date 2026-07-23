import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Monday.com AI Business Intelligence Agent"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"

    # Monday.com API Configuration
    MONDAY_API_TOKEN: Optional[str] = None
    MONDAY_API_URL: str = "https://api.monday.com/v2"
    MONDAY_DEALS_BOARD_ID: Optional[str] = None
    MONDAY_WORK_ORDERS_BOARD_ID: Optional[str] = None

    # OpenAI API Configuration
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o"

    # Cache Settings
    CACHE_TTL_SECONDS: int = 300  # 5 minutes cache for board data

    # Environment
    ENVIRONMENT: str = "development"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
