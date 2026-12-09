"""Typed configuration for the health-only Phase 1A runtime."""

from enum import StrEnum
from pathlib import Path
from typing import Annotated

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict, SettingsError


class ConfigurationError(RuntimeError):
    """The runtime cannot use the supplied settings."""


class Profile(StrEnum):
    LOCAL = "local"
    DEVELOPMENT = "development"
    TESTING = "testing"
    QA = "qa"
    UAT = "uat"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="APP_",
        frozen=True,
        extra="forbid",
        hide_input_in_errors=True,
        env_file_encoding="utf-8",
    )

    env: Profile = Profile.LOCAL
    name: Annotated[str, Field(min_length=1, max_length=100)] = "fastapi-enterprise-starter"
    providers: Annotated[tuple[str, ...], Field(max_length=32)] = ()
    readiness_timeout_seconds: Annotated[float, Field(gt=0, le=5, allow_inf_nan=False)] = 0.25

    def require_available_profile(self) -> None:
        if self.env not in (Profile.LOCAL, Profile.DEVELOPMENT, Profile.TESTING):
            raise ConfigurationError("Deployment profile unavailable in Phase 1A")


def load_settings(*, env_file: Path | None = None) -> Settings:
    try:
        # The generated Settings signature omits Pydantic’s supported source override.
        process = Settings(_env_file=None)  # type: ignore[call-arg]
        if env_file is None:
            return process

        if process.env not in (Profile.LOCAL, Profile.DEVELOPMENT):
            raise ConfigurationError("Explicit dotenv is available only in local or development")
        if not env_file.is_file():
            raise ConfigurationError("Explicit dotenv file is unavailable")
        configured = Settings(_env_file=env_file)  # type: ignore[call-arg]
        if configured.env != process.env:
            raise ConfigurationError("Dotenv cannot change the process profile")
        return configured
    except (ValidationError, SettingsError, OSError, UnicodeError):
        raise ConfigurationError("Invalid app settings") from None
