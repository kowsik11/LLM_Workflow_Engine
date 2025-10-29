from __future__ import annotations

import logging

from sqlalchemy import create_engine

from lwe.db.base import Base

logger = logging.getLogger(__name__)


def init_db(url: str) -> None:
    logger.info("Initializing database schema", extra={"url": url})
    engine = create_engine(url)
    Base.metadata.create_all(bind=engine)
