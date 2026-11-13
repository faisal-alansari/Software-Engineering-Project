"""Load settings, model list and the API key from files, not from code."""

import csv
import os
import secrets
import tomllib
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from pid_scope.core.models import ModelSpec, Settings

PROJECT_DIR = Path(__file__).resolve().parents[2]  # the "Implementation Deliverable" folder
CONFIG_DIR = PROJECT_DIR / "config"


class ConfigError(RuntimeError):
    """A setting or the API key is missing or wrong."""


def _read_toml(name: str) -> dict:
    with open(CONFIG_DIR / name, "rb") as file:
        return tomllib.load(file)


def load_settings() -> Settings:
    data = _read_toml("settings.toml")
    image, reading, export = data["image"], data["reading"], data["export"]
    return Settings(
        image_scale=float(image["scale"]),
        tile_size=int(image["tile_size"]),
        tile_overlap=int(image["tile_overlap"]),
        pdf_dpi=int(image["pdf_dpi"]),
        max_parallel_calls=int(reading["max_parallel_calls"]),
        request_timeout_seconds=float(reading["request_timeout_seconds"]),
        max_output_tokens=int(reading["max_output_tokens"]),
        merge_iou=float(reading["merge_iou"]),
        mark_colour=tuple(float(value) for value in export["mark_colour"]),
        mark_width_pt=float(export["mark_width_pt"]),
        mark_padding_px=float(export["mark_padding_px"]),
    )


def load_models() -> dict[str, ModelSpec]:
    return {
        name: ModelSpec(name=name, openrouter_id=entry["openrouter_id"],
                        box_format=entry["box_format"], reasoning=entry.get("reasoning"),
                        structured_output=entry.get("structured_output", True))
        for name, entry in _read_toml("models.toml").items()
    }


def load_targets() -> dict[str, float]:
    return {key: float(value) for key, value in _read_toml("targets.toml").items()}


def load_tag_prefixes() -> dict[str, tuple[str, str]]:
    """{prefix: (item_class, kind)} from config/tag_prefixes.csv. Lines starting with # are notes."""
    with open(CONFIG_DIR / "tag_prefixes.csv", encoding="utf-8") as file:
        lines = [line for line in file if not line.startswith("#")]
    return {row["prefix"].upper(): (row["item_class"], row["kind"]) for row in csv.DictReader(lines)}


def path_setting(key: str) -> Path:
    return PROJECT_DIR / _read_toml("settings.toml")["paths"][key]


def load_prompt(key: str = "read_prompt") -> str:
    return path_setting(key).read_text(encoding="utf-8")


def get_api_key() -> str:
    load_dotenv(PROJECT_DIR / ".env")
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise ConfigError("OPENROUTER_API_KEY is not set. Copy .env.example to .env and add your key.")
    return key


@dataclass(frozen=True)
class WebSettings:
    """Settings of the website. Limits come from config/settings.toml [web];
    secrets and deployment values come from environment variables."""

    database_url: str
    data_dir: Path
    access_code: str  # empty = no access code (local use only)
    session_secret: str
    max_upload_mb: int
    max_pages: int
    retention_days: int
    cleanup_interval_seconds: int
    model: str


def load_web_settings() -> WebSettings:
    load_dotenv(PROJECT_DIR / ".env")
    web = _read_toml("settings.toml")["web"]
    data_dir = Path(os.environ.get("DATA_DIR", "") or PROJECT_DIR / "data" / "web")
    database_url = os.environ.get("DATABASE_URL", "").strip() or f"sqlite:///{data_dir / 'app.db'}"
    # Supabase and Railway give "postgresql://..."; SQLAlchemy needs the driver name (psycopg 3).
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
        model=str(web["model"]),
    )
