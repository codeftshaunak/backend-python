from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict
from typing import Optional


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"  # Ignore extra fields from .env
    )

    # App Settings
    APP_NAME: str = "Zeework API"
    DEBUG: bool = False
    PORT: int = 8000
    ENVIRONMENT: str = "development"

    # Database
    DB_URL: str = "mongodb://localhost:27017/zeework"
    MONGODB_URL: Optional[str] = None
    DATABASE_NAME: str = "zeework"

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_URL: Optional[str] = None

    @property
    def mongodb_url(self) -> str:
        return self.DB_URL or self.MONGODB_URL or "mongodb://localhost:27017/zeework"

    @property
    def redis_url(self) -> str:
        if self.REDIS_URL:
            return self.REDIS_URL
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}"

    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # AWS
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str = "us-east-1"
    AWS_BUCKET_NAME: str

    # Stripe
    STRIPE_SECRET_KEY: str
    STRIPE_PUBLISHABLE_KEY: str

    # Email
    EMAIL_FROM: str = "noreply@zeework.com"


settings = Settings()