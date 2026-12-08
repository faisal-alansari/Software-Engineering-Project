"""Load the settings from files, not from code."""

import os
import secrets
import tomllib
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from pid_scope.core.models import Settings

PROJECT_DIR = Path(__file__).resolve().parents[2]  # the extracted submission folder
CONFIG_DIR = PROJECT_DIR / "config"


class ConfigError(RuntimeError):
    """A setting is missing or wrong."""


def _read_toml(name: str) -> dict:
    with open(CONFIG_DIR / name, "rb") as file:
        return tomllib.load(file)


def _colour(values: list) -> tuple[float, float, float]:
    red, green, blue = (float(value) for value in values)
    return red, green, blue


def load_settings() -> Settings:
    data = _read_toml("settings.toml")
    image, detector, ocr, export = data["image"], data["detector"], data["ocr"], data["export"]
    return Settings(
        pdf_dpi=int(image["pdf_dpi"]),
        max_page_px=int(image["max_page_px"]),
        weights=str(PROJECT_DIR / detector["weights"]),
        confidence=float(detector["confidence"]),
        collect_confidence=float(detector["collect_confidence"]),
        agnostic_nms=bool(detector["agnostic_nms"]),
        target_short_side=int(detector["target_short_side"]),
        tile_size=int(detector["tile_size"]),
        tile_overlap=int(detector["tile_overlap"]),
        merge_overlap=float(detector["merge_overlap"]),
        edge_px=float(detector["edge_px"]),
        batch_size=int(detector["batch_size"]),
        ocr_enabled=bool(ocr["enabled"]),
        ocr_padding=float(ocr["padding"]),
        ocr_min_height=int(ocr["min_height_px"]),
        ocr_max_height=int(ocr["max_height_px"]),
        class_colours={name: _colour(rgb) for name, rgb in export["class_colours"].items()},
        default_colour=_colour(export["default_colour"]),
        mark_width_pt=float(export["mark_width_pt"]),
        mark_padding_px=float(export["mark_padding_px"]),
    )


@dataclass(frozen=True)
class WebSettings:
    """Settings of the website. Limits come from config/settings.toml [web];
    secrets and local values come from environment variables."""

    database_url: str
    data_dir: Path
    access_code: str  # empty = no access code (local use only)
    session_secret: str
    max_upload_mb: int
    max_pages: int
    retention_days: int
    cleanup_interval_seconds: int


def load_web_settings() -> WebSettings:
    load_dotenv(PROJECT_DIR / ".env")
    web = _read_toml("settings.toml")["web"]
    data_dir = Path(os.environ.get("DATA_DIR", "") or PROJECT_DIR / "data" / "web")
    database_url = os.environ.get("DATABASE_URL", "").strip() or f"sqlite:///{data_dir / 'app.db'}"
    # PostgreSQL addresses are written "postgresql://..."; SQLAlchemy needs the driver name (psycopg 3).
    if database_url.startswith("postgres://"):
        database_url = "postgresql://" + database_url.removeprefix("postgres://")
    if database_url.startswith("postgresql://"):
        database_url = "postgresql+psycopg://" + database_url.removeprefix("postgresql://")
    access_code = os.environ.get("ACCESS_CODE", "").strip()
    session_secret = os.environ.get("SESSION_SECRET", "").strip()
    if access_code and not session_secret:
        raise ConfigError("SESSION_SECRET must be set when ACCESS_CODE is set.")
    return WebSettings(
        database_url=database_url,
        data_dir=data_dir,
        access_code=access_code,
        # Without a fixed secret, sessions end when the app restarts (fine for local use).
        session_secret=session_secret or secrets.token_hex(32),
        max_upload_mb=int(web["max_upload_mb"]),
        max_pages=int(web["max_pages"]),
        retention_days=int(web["retention_days"]),
        cleanup_interval_seconds=int(web["cleanup_interval_seconds"]),
    )
