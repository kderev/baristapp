"""Pytest fixtures for BaristApp backend tests with isolated SQLite WAL + Alembic migrations."""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient

from alembic import command
from app.core.config import Settings, get_settings
from app.core.database import reset_db_manager
from app.core.security import auth_rate_limiter
from app.main import create_app


def run_alembic_upgrade(database_url: str) -> None:
    backend_dir = Path(__file__).resolve().parent.parent
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))
    alembic_cfg.attributes["database_url"] = database_url
    command.upgrade(alembic_cfg, "head")


@pytest.fixture()
def test_settings(tmp_path: Path) -> Settings:
    data_dir = tmp_path / "data"
    settings = Settings(
        data_dir=data_dir,
        secret_key="test-secret-key-with-at-least-32-characters-for-baristapp",
        cookie_secure=False,
        allow_registration=True,
        auth_rate_limit_max=100,
        auth_rate_limit_window_s=60,
        max_upload_mb=1,
    )
    settings.ensure_directories()
    return settings


@pytest.fixture()
def app_instance(test_settings: Settings) -> Generator:
    auth_rate_limiter.reset()
    run_alembic_upgrade(test_settings.resolved_database_url)
    reset_db_manager(test_settings)

    app = create_app(test_settings)
    app.dependency_overrides[get_settings] = lambda: test_settings
    yield app
    app.dependency_overrides.clear()


@pytest.fixture()
def client(app_instance) -> Generator[TestClient, None, None]:
    with TestClient(app_instance) as c:
        yield c


@pytest.fixture()
def auth_client(app_instance) -> Generator[tuple[TestClient, str], None, None]:
    """Authenticated admin TestClient returning (client, csrf_token)."""
    with TestClient(app_instance) as c:
        resp = c.post(
            "/api/v1/auth/bootstrap",
            json={
                "email": "barista@example.com",
                "password": "StrongPassword123!",
                "display_name": "Kevin",
                "locale": "fr",
            },
        )
        assert resp.status_code == 201, resp.text
        csrf = resp.json()["csrf_token"]
        yield c, csrf


@pytest.fixture()
def second_user_client(app_instance, auth_client) -> Generator[tuple[TestClient, str], None, None]:
    """Second authenticated user in a separate cookie jar for cross-user isolation tests."""
    with TestClient(app_instance) as c:
        resp = c.post(
            "/api/v1/auth/register",
            json={
                "email": "other@example.com",
                "password": "OtherStrongPassword123!",
                "display_name": "Other",
                "locale": "en",
            },
        )
        assert resp.status_code == 201, resp.text
        csrf = resp.json()["csrf_token"]
        yield c, csrf
