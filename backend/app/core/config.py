"""Application configuration loaded from environment variables (BARISTAPP_*)."""

from __future__ import annotations

import logging
import os
import secrets
import threading
from functools import lru_cache
from pathlib import Path

from pydantic import Field, PrivateAttr
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger("baristapp.config")

DEFAULT_INSECURE_SECRET = "change-me-generate-a-long-random-secret-key"
_SECRET_KEY_LOCK = threading.Lock()


class Settings(BaseSettings):
    """Typed runtime settings for BaristApp."""

    model_config = SettingsConfigDict(
        env_prefix="BARISTAPP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    _cached_secret_key: str | None = PrivateAttr(default=None)

    app_name: str = "BaristApp"
    app_version: str = "1.2.4"
    environment: str = Field(default="production")

    # Persistence
    data_dir: Path = Field(default=Path("./data"))
    database_url: str | None = Field(default=None)

    # Security & sessions
    secret_key: str = Field(default="")
    cookie_name: str = Field(default="baristapp_session")
    cookie_secure: bool = Field(default=False)
    session_days: int = Field(default=30, ge=1, le=365)
    allow_local_network: bool = Field(default=False)
    allow_registration: bool = Field(default=False)
    auth_rate_limit_max: int = Field(default=20, ge=1)
    auth_rate_limit_window_s: int = Field(default=300, ge=10)
    webauthn_rp_id: str = Field(default="")
    webauthn_allowed_origins: str = Field(default="")

    # Automated SQLite WAL backups
    auto_backup_enabled: bool = Field(default=True)
    backup_retention_count: int = Field(default=7, ge=1, le=90)

    # Uploads
    max_upload_mb: int = Field(default=5, ge=1, le=20)

    # Frontend static serving & CORS
    static_dir: Path | None = Field(default=None)
    cors_origins: str = Field(default="")

    def permits_local_network(self, role: str) -> bool:
        """Registration can change after accounts exist. Check the caller on every request."""
        return role == "admin" or self.allow_local_network

    @property
    def resolved_data_dir(self) -> Path:
        return self.data_dir.resolve()

    @property
    def uploads_dir(self) -> Path:
        return self.resolved_data_dir / "uploads"

    @property
    def backups_dir(self) -> Path:
        return self.resolved_data_dir / "backups"

    @property
    def resolved_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        db_path = self.resolved_data_dir / "baristapp.db"
        return f"sqlite:///{db_path}"

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def cors_origin_list(self) -> list[str]:
        if not self.cors_origins.strip():
            return []
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def webauthn_allowed_origin_list(self) -> list[str]:
        if not self.webauthn_allowed_origins.strip():
            return []
        return [o.strip().rstrip("/") for o in self.webauthn_allowed_origins.split(",") if o.strip()]

    def ensure_directories(self) -> None:
        self.resolved_data_dir.mkdir(parents=True, exist_ok=True)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)

    def resolve_secret_key(self) -> str:
        """Return a stable secret key, persisting a generated key in data_dir if unset."""
        if self.secret_key and self.secret_key != DEFAULT_INSECURE_SECRET:
            return self.secret_key

        if self._cached_secret_key is not None:
            return self._cached_secret_key

        with _SECRET_KEY_LOCK:
            if self._cached_secret_key is not None:
                return self._cached_secret_key

            self.ensure_directories()
            key_file = self.resolved_data_dir / ".secret_key"
            if key_file.exists():
                stored = key_file.read_text(encoding="utf-8").strip()
                if len(stored) >= 32:
                    self._cached_secret_key = stored
                    return stored

            generated = secrets.token_urlsafe(48)
            fd = os.open(
                str(key_file),
                os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
                0o600,
            )
            try:
                os.write(fd, generated.encode("utf-8"))
            finally:
                os.close(fd)
            logger.warning(
                "BARISTAPP_SECRET_KEY was not explicitly configured; generated and stored a local key "
                "at %s. Set BARISTAPP_SECRET_KEY explicitly in production.",
                key_file,
            )
            self._cached_secret_key = generated
            return generated


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
