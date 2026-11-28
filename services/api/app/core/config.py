# SPDX-License-Identifier: AGPL-3.0-or-later
"""Application configuration loaded from environment variables with production safety guards."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

DEV_DEFAULT_JWT_SECRET = "dev-only-change-in-production-min-32-chars-secret-key"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "NAVIC — AI Virtual Master Tailor API"
    app_version: str = "0.2.1"
    environment: str = "development"

    database_url: str = "postgresql+psycopg://tailor:tailor_dev_pass@localhost:5432/master_tailor"

    jwt_secret_key: str = DEV_DEFAULT_JWT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    auth_rate_limit_enabled: bool = True
    auth_rate_limit_max_requests: int = 30
    auth_rate_limit_window_seconds: int = 60

    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    def validate_runtime_security(self) -> None:
        """Refuse insecure default secrets when running in production/staging."""
        env = self.environment.strip().lower()
        if env in ("production", "prod", "staging"):
            if (
                not self.jwt_secret_key
                or self.jwt_secret_key == DEV_DEFAULT_JWT_SECRET
                or len(self.jwt_secret_key) < 32
            ):
                raise RuntimeError(
                    "Refusing to start in production/staging with default or weak JWT_SECRET_KEY. "
                    "Generate a random 32+ character secret and set JWT_SECRET_KEY in the environment."
                )
            if "tailor_dev_pass" in self.database_url:
                raise RuntimeError(
                    "Refusing to start in production/staging with the development database password."
                )


@lru_cache
def get_settings() -> Settings:
    return Settings()
