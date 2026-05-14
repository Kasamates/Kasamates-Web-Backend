import os
from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "Kasamates"
    APP_ENV: str = "development"
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    DATABASE_URL: str = "sqlite:///./kasamates.db"

    GROQ_API_KEY: str = ""

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "Kasamates <noreply@kasamates.in>"

    FAST2SMS_API_KEY: str = ""

    FRONTEND_URLS: str = "http://localhost:3000,https://kasamates.in"

    ADMIN_EMAIL: str = "admin@kasamates.in"
    ADMIN_PASSWORD: str = "Admin@kasa2024"

    UPLOAD_DIR: str = "uploads"

    OTP_EXPIRE_MINUTES: int = 10
    FREE_MESSAGE_LIMIT: int = 5

    @property
    def allowed_origins(self) -> List[str]:
        return [u.strip() for u in self.FRONTEND_URLS.split(",")]

    @property
    def is_dev(self) -> bool:
        return self.APP_ENV == "development"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
