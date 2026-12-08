#!/usr/bin/env bash
# Run after the PostgreSQL setup in README.md. Default: this Mac only.
# Use --lan for the supervised demo; ACCESS_CODE and SESSION_SECRET are required.
set -euo pipefail
cd "$(dirname "$0")"
host=127.0.0.1
case "${1:-}" in
  "") ;;
  --lan) host=0.0.0.0 ;;
  *) echo "Usage: bash run_local.sh [--lan]" >&2; exit 2 ;;
esac
[ "$#" -le 1 ] || { echo "Usage: bash run_local.sh [--lan]" >&2; exit 2; }
uv sync --quiet
uv run python - "$host" <<'PYTHON'
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from pid_scope.config import ConfigError, load_settings, load_web_settings

try:
    settings = load_web_settings()
    if sys.argv[1] == "0.0.0.0" and not (settings.access_code and settings.session_secret):
        raise ConfigError("LAN mode requires ACCESS_CODE and SESSION_SECRET in .env.")
    url = make_url(settings.database_url)
    if url.get_backend_name() != "postgresql" or url.host not in (None, "localhost", "127.0.0.1", "::1"):
        raise ConfigError("Set DATABASE_URL to local PostgreSQL; follow README database setup first.")
    engine = create_engine(settings.database_url)
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        raise ConfigError("Cannot connect to local PostgreSQL. Follow README database setup first.") from None
    finally:
        engine.dispose()
    weights = Path(load_settings().weights)
    if not weights.is_file():
        print("Model file is absent: the website will open, but processing needs separately authorised weights.")
except ConfigError as error:
    raise SystemExit(str(error)) from None
PYTHON
exec uv run uvicorn pid_scope.web.app:create_app --factory --host "$host" --port 8000
