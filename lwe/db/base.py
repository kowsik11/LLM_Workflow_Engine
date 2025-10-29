from __future__ import annotations

import uuid
from datetime import datetime

import pendulum
from sqlalchemy import DateTime, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base declarative class."""

    type_annotation_map = {
        datetime: DateTime(timezone=True),
    }


class UUIDMixin:
    """Mixin providing a UUID primary key."""

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )


class TimestampMixin:
    """Mixin adding created_at timestamp."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: pendulum.now("UTC"), nullable=False
    )
