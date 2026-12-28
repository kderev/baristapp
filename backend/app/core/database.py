"""SQLite WAL database engine and session management."""

from __future__ import annotations

import unicodedata
from collections.abc import Generator
from typing import Any

from sqlalchemy import ColumnElement, Engine, create_engine, event, func, or_
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings


def fold_text(value: str | None) -> str | None:
    """Lowercase and strip accents so that "ethiopie" matches "Éthiopie"."""
    if value is None:
        return None
    decomposed = unicodedata.normalize("NFD", str(value))
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


def matches_text(term: str, *columns: Any) -> ColumnElement[bool]:
    """Case- and accent-insensitive search; "%" and "_" in the term are literal."""
    folded = fold_text(term) or ""
    return or_(*(func.fold_text(column).contains(folded, autoescape=True) for column in columns))


def _configure_sqlite_pragmas(dbapi_connection: Any, _connection_record: Any) -> None:
    """Enforce WAL mode, foreign keys, and reasonable busy timeout on every SQLite connection."""
    dbapi_connection.create_function("fold_text", 1, fold_text, deterministic=True)
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA synchronous=NORMAL;")
        cursor.execute("PRAGMA busy_timeout=5000;")
        cursor.execute("PRAGMA temp_store=MEMORY;")
    finally:
        cursor.close()


def create_db_engine(database_url: str) -> Engine:
    is_sqlite = database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    engine = create_engine(
        database_url,
        connect_args=connect_args,
        future=True,
        pool_pre_ping=True,
    )
    if is_sqlite:
        event.listen(engine, "connect", _configure_sqlite_pragmas)
    return engine


class DatabaseManager:
    """Holds the active engine and sessionmaker so tests can override cleanly."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.settings.ensure_directories()
        self.engine = create_db_engine(self.settings.resolved_database_url)
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
            class_=Session,
        )

    def get_session(self) -> Generator[Session, None, None]:
        db = self.session_factory()
        try:
            yield db
        finally:
            db.close()

    def dispose(self) -> None:
        self.engine.dispose()


_db_manager: DatabaseManager | None = None


def get_db_manager() -> DatabaseManager:
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager


def reset_db_manager(settings: Settings | None = None) -> DatabaseManager:
    global _db_manager
    if _db_manager is not None:
        _db_manager.dispose()
    _db_manager = DatabaseManager(settings=settings)
    return _db_manager


def get_db() -> Generator[Session, None, None]:
    yield from get_db_manager().get_session()
