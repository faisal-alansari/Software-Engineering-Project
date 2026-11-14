"""Database tables of the website (SQLAlchemy).

PostgreSQL (Supabase) in the cloud; SQLite for local runs and the tests.
Every row belongs to one browser session, and every query in store.py
filters by that session, so users never see each other's data (NFR-05).
"""

from datetime import UTC, datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

# Drawing states (A.3, simplified): no stages, so "processing" ends in "in_review" or "failed".
QUEUED, PROCESSING, IN_REVIEW, APPROVED, FAILED = "queued", "processing", "in_review", "approved", "failed"
INCLUDE, EXCLUDE, REVIEW = "Include", "Exclude", "Review"


def now() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class UserSession(Base):
    """One anonymous browser session (the cookie holds its id)."""

    __tablename__ = "user_session"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    last_active_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

    uploads: Mapped[list["Upload"]] = relationship(back_populates="session", cascade="all, delete-orphan")


class Upload(Base):
    """One uploaded file. Each page of it is a separate drawing (FR-02)."""

    __tablename__ = "upload"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("user_session.id", ondelete="CASCADE"), index=True)
    file_name: Mapped[str] = mapped_column(String(255))  # the name the user gave, shown on screen only
    stored_path: Mapped[str] = mapped_column(Text)  # our own safe name on disk
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

    session: Mapped[UserSession] = relationship(back_populates="uploads")
    drawings: Mapped[list["Drawing"]] = relationship(back_populates="upload", cascade="all, delete-orphan")


class Drawing(Base):
    """One page of an upload, processed, reviewed and approved on its own."""

    __tablename__ = "drawing"

    id: Mapped[int] = mapped_column(primary_key=True)
    upload_id: Mapped[int] = mapped_column(ForeignKey("upload.id", ondelete="CASCADE"), index=True)
    session_id: Mapped[str] = mapped_column(String(64), index=True)
    page_no: Mapped[int] = mapped_column(Integer)
    page_image: Mapped[str] = mapped_column(Text)  # the page image the model reads and the screen shows
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    state: Mapped[str] = mapped_column(String(20), default=QUEUED, index=True)
    error: Mapped[str] = mapped_column(Text, default="")
    # FR-25: what produced the result, so every result can be traced.
    versions: Mapped[dict] = mapped_column(JSON, default=dict)
    seconds: Mapped[float] = mapped_column(Float, default=0.0)
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    exported_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    export_outdated: Mapped[bool] = mapped_column(Boolean, default=False)  # FR-19
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)

    upload: Mapped[Upload] = relationship(back_populates="drawings")
    items: Mapped[list["ItemRow"]] = relationship(back_populates="drawing", cascade="all, delete-orphan",
                                                  order_by="ItemRow.number")


class ItemRow(Base):
    """One symbol on a drawing: what the system suggested and what the user decided."""

    __tablename__ = "item"

    id: Mapped[int] = mapped_column(primary_key=True)
    drawing_id: Mapped[int] = mapped_column(ForeignKey("drawing.id", ondelete="CASCADE"), index=True)
    number: Mapped[int] = mapped_column(Integer)  # item id from the core, shown as "#12"
    item_class: Mapped[str] = mapped_column(String(40))
    kind: Mapped[str] = mapped_column(String(40), default="")
    tag_model: Mapped[str] = mapped_column(String(120), default="")  # tag as read by the model (kept, FR-14)
    tag: Mapped[str] = mapped_column(String(120), default="")  # current tag, may be edited by the user
    # The box. Stored as box_xmin etc.: PostgreSQL reserves "xmin" and "xmax" for its own columns.
    xmin: Mapped[float] = mapped_column("box_xmin", Float)
    ymin: Mapped[float] = mapped_column("box_ymin", Float)
    xmax: Mapped[float] = mapped_column("box_xmax", Float)
    ymax: Mapped[float] = mapped_column("box_ymax", Float)
    # FR-07: the system's first suggestion is kept even after the user changes the status (FR-09).
    initial_status: Mapped[str] = mapped_column(String(10))
    rule_ids: Mapped[str] = mapped_column(String(60), default="")
    reason: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(10))
    changed_by_user: Mapped[bool] = mapped_column(Boolean, default=False)
    hidden: Mapped[bool] = mapped_column(Boolean, default=False)  # FR-12 "Not equipment"

    drawing: Mapped[Drawing] = relationship(back_populates="items")
    changes: Mapped[list["Change"]] = relationship(back_populates="item", cascade="all, delete-orphan",
                                                   order_by="Change.at")


class Change(Base):
    """FR-15: one user edit (item, field, old value, new value, time)."""

    __tablename__ = "change"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("item.id", ondelete="CASCADE"), index=True)
    field: Mapped[str] = mapped_column(String(20))
    old: Mapped[str] = mapped_column(Text)
    new: Mapped[str] = mapped_column(Text)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

    item: Mapped[ItemRow] = relationship(back_populates="changes")


def make_session_factory(database_url: str) -> sessionmaker:
    """Connect to the database and create the tables if they do not exist yet."""
    engine = _make_engine(database_url)
    Base.metadata.create_all(engine)
    return sessionmaker(engine, expire_on_commit=False)


def _make_engine(database_url: str) -> Engine:
    if database_url.startswith("sqlite"):
        # The web requests and the worker thread share the SQLite file.
        return create_engine(database_url, connect_args={"check_same_thread": False})
    # pool_pre_ping: drop connections the cloud database closed while idle.
    return create_engine(database_url, pool_pre_ping=True, pool_size=5)
