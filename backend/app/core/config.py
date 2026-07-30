from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Project
    PROJECT_NAME: str = "MolaCove"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://molacove:changeme@db:5432/molacove_db"

    # Security
    SECRET_KEY: str = "change-this-secret-key"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    ALGORITHM: str = "HS256"

    # JWT (named per task spec — alias for SECRET_KEY/ACCESS_TOKEN_EXPIRE_MINUTES)
    JWT_SECRET: str = "change-this-jwt-secret"
    JWT_EXPIRE_MINUTES: int = 30  # 30 minutes
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # 30 minutes
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30  # 30 days

    # File uploads
    UPLOAD_DIR: str = "/app/uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    THUMBNAIL_WIDTH: int = 320
    MEDIUM_WIDTH: int = 800
    ORIGINAL_MAX_WIDTH: int = 1600

    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://frontend:3000"]

    # Misc
    DEBUG: bool = False


settings = Settings()
