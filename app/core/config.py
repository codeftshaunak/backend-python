from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "Zeework API"
    DEBUG: bool = False
    PORT: int = 8000
    ENVIRONMENT: str = "development"

    # Database
    MONGODB_URL: str = "mongodb://localhost:27017/zeework"
    DATABASE_NAME: str = "zeework"

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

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

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()