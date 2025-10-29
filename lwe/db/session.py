from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

logger = logging.getLogger(__name__)

DEFAULT_SQLITE_URL = "sqlite:///./lwe.db"


class DatabaseSessionManager:
    """Manage SQLAlchemy engine and sessions."""

    def __init__(self, url: str | None = None) -> None:
        self._url = url or DEFAULT_SQLITE_URL
        self._engine: Engine | None = None
        self._session_factory: sessionmaker[Session] | None = None

    @property
    def engine(self) -> Engine:
        if self._engine is None:
            logger.info("Creating database engine", extra={"url": self._url})
            self._engine = create_engine(self._url, pool_pre_ping=True, future=True)
        return self._engine

    @property
    def session_factory(self) -> sessionmaker[Session]:
        if self._session_factory is None:
            self._session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)
        return self._session_factory

    @contextmanager
    def session_scope(self) -> Generator[Session, None, None]:
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception:  # pragma: no cover - rolled up to caller
            session.rollback()
            logger.exception("Rolling back session due to exception")
            raise
        finally:
            session.close()


db_manager = DatabaseSessionManager()
