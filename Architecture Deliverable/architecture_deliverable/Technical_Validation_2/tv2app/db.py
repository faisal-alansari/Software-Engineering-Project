"""Database tables (minimal subset of the Phase 5 schema needed for TV2)."""
import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, BigInteger, DateTime, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from tv2app.config import SQLALCHEMY_URL

engine = create_engine(SQLALCHEMY_URL, pool_size=10, max_overflow=10, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def now():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class UserSession(Base):
    __tablename__ = "user_session"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    last_activity: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Drawing(Base):
    __tablename__ = "drawing"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_session.id", ondelete="CASCADE"), index=True)
    file_path: Mapped[str] = mapped_column(Text)          # server-generated UUID path
    page_no: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default="Queued")
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    job_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    test_mode: Mapped[str] = mapped_column(String(20), default="succeed")
    render_dpi: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)


class Item(Base):
    __tablename__ = "item"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    drawing_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("drawing.id", ondelete="CASCADE"), index=True)
    project_type: Mapped[str] = mapped_column(String(40))
    bbox_px: Mapped[list] = mapped_column(JSON)
    system_status: Mapped[str] = mapped_column(String(10))
    final_status: Mapped[str | None] = mapped_column(String(10), nullable=True)
    rule_id: Mapped[str] = mapped_column(String(10))
    kks: Mapped[str | None] = mapped_column(String(40), nullable=True)


class ChangeLog(Base):
    __tablename__ = "change_log"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    item_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("item.id", ondelete="CASCADE"))
    field: Mapped[str] = mapped_column(String(20))
    old: Mapped[str | None] = mapped_column(String(40), nullable=True)
    new: Mapped[str | None] = mapped_column(String(40), nullable=True)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


def create_all():
    Base.metadata.create_all(engine)
