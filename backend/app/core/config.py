
from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    ENVIRONMENT: str = "development"
    APP_NAME: str = "AgriSathi"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = Field(
        default="mysql+pymysql://agrisathi_user:CHANGE_ME_STRONG_DB_PASSWORD@localhost:3306/agrisathi_db?charset=utf8mb4"
    )

    # JWT security: a strong secret is mandatory
    JWT_SECRET_KEY: str = Field(min_length=64)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    REFRESH_COOKIE_NAME: str = "agrisathi_refresh_token"
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"

    INITIAL_ADMIN_EMAIL: str = "admin@agrisathi.in"
    INITIAL_ADMIN_PASSWORD: str = ""

    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    DATA_GOV_API_KEY: str = ""
    AGMARKNET_RESOURCE_ID: str = "9ef84268-d588-465a-a308-a864a43d0070"

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret(cls, value: str) -> str:
        if value.strip() != value or len(value) < 64:
            raise ValueError("JWT_SECRET_KEY must contain at least 64 characters")

        if any(word in value.lower() for word in ("change_me", "placeholder", "your_secret")):
            raise ValueError("JWT_SECRET_KEY must not contain a placeholder value")

        return value

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
