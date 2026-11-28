"""SQLite WAL pragmas, Alembic upgrade/downgrade, and persistence across engine restarts."""

from __future__ import annotations

from pathlib import Path

from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from alembic import command
from app.core.config import Settings, get_settings
from app.core.database import get_db_manager, reset_db_manager
from app.core.security import auth_rate_limiter
from app.main import create_app


def test_sqlite_wal_foreign_keys_and_restart_persistence(tmp_path: Path) -> None:
    auth_rate_limiter.reset()
    data_dir = tmp_path / "persistent_data"
    settings = Settings(
        data_dir=data_dir,
        secret_key="persistent-test-secret-key-with-plenty-of-entropy-1234",
        cookie_secure=False,
    )
    settings.ensure_directories()

    backend_dir = Path(__file__).resolve().parent.parent
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))
    alembic_cfg.attributes["database_url"] = settings.resolved_database_url

    # Verify upgrade -> downgrade -> upgrade cycle works cleanly
    command.upgrade(alembic_cfg, "head")
    command.downgrade(alembic_cfg, "base")
    command.upgrade(alembic_cfg, "head")

    manager = reset_db_manager(settings)
    with manager.engine.connect() as conn:
        journal_mode = conn.execute(text("PRAGMA journal_mode;")).scalar()
        fk_enabled = conn.execute(text("PRAGMA foreign_keys;")).scalar()
        assert str(journal_mode).lower() == "wal"
        assert fk_enabled == 1

    # Write user + coffee in first app lifecycle
    app1 = create_app(settings)
    app1.dependency_overrides[get_settings] = lambda: settings
    with TestClient(app1) as c1:
        assert c1.get("/api/v1/health").status_code == 200
        boot = c1.post(
            "/api/v1/auth/bootstrap",
            json={"email": "persist@example.com", "password": "VeryStrongPassword123!"},
        )
        assert boot.status_code == 201
        csrf = boot.json()["csrf_token"]
        coffee = c1.post(
            "/api/v1/coffees",
            json={"name": "Guatemala Huehuetenango"},
            headers={"X-CSRF-Token": csrf},
        )
        assert coffee.status_code == 201

    # Dispose DB engine completely and simulate a fresh process restart on same data_dir
    get_db_manager().dispose()
    reset_db_manager(settings)

    app2 = create_app(settings)
    app2.dependency_overrides[get_settings] = lambda: settings
    with TestClient(app2) as c2:
        login = c2.post(
            "/api/v1/auth/login",
            json={"email": "persist@example.com", "password": "VeryStrongPassword123!"},
        )
        assert login.status_code == 200
        coffees = c2.get("/api/v1/coffees")
        assert coffees.status_code == 200
        assert [item["name"] for item in coffees.json()] == ["Guatemala Huehuetenango"]
