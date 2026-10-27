"""Environment-driven settings (Phase 2 C8 pattern, reduced to what TV2 needs)."""
import os
from pathlib import Path

DB_NAME = os.environ.get("TV2_DB", "pid_tv2")
CONNINFO = os.environ.get("TV2_CONNINFO", f"postgresql://localhost:5432/{DB_NAME}")
SQLALCHEMY_URL = CONNINFO.replace("postgresql://", "postgresql+psycopg://", 1)
DATA_ROOT = Path(os.environ.get("TV2_DATA_ROOT", Path.home() / "pid_tv_data" / "tv2_store"))
TIME_LIMIT_S = float(os.environ.get("TV2_TIME_LIMIT_S", "600"))     # 10 min per drawing (ADR-004)
STALL_HEARTBEAT_S = float(os.environ.get("TV2_STALL_HEARTBEAT_S", "30"))
TEST_MODE = os.environ.get("TV2_TEST_MODE") == "1"                  # enables stub pipeline modes
MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_PAGES = 10
RENDER_DPI = 300
