from collections.abc import Iterator
from datetime import date, datetime, time, timezone
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.config import get_settings


class Base(DeclarativeBase):
    pass


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Document(Base):
    """Metadata of an ingested document."""

    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(primary_key=True)
    filename: Mapped[str]
    chunking_strategy: Mapped[str]
    chunk_count: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(default=utc_now)


class Booking(Base):
    """A booked interview."""

    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str]
    name: Mapped[str]
    email: Mapped[str]
    date: Mapped[date]
    time: Mapped[time]
    created_at: Mapped[datetime] = mapped_column(default=utc_now)


@lru_cache
def get_engine() -> Engine:
    return create_engine(get_settings().database_url)


def init_db() -> None:
    Base.metadata.create_all(get_engine())


def get_db() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield session
