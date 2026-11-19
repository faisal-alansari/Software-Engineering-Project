#!/usr/bin/env bash
# Start the system on this Mac for the supervised demo (no containers, as in the architecture).
#   bash run_local.sh            # website on http://localhost:8000 and http://<this Mac's IP>:8000
# Needs: uv, Homebrew PostgreSQL 18, the model file (see README, "The model file").
set -euo pipefail
cd "$(dirname "$0")"

uv sync --quiet

# Database: local PostgreSQL, one database for the website.
brew services start postgresql@18 >/dev/null
for _ in $(seq 1 20); do pg_isready -q && break; sleep 0.5; done
psql -d postgres -Atc "SELECT 1 FROM pg_database WHERE datname = 'pid_scope'" | grep -q 1 || createdb pid_scope
grep -q '^DATABASE_URL=.' .env 2>/dev/null || echo "Tip: set DATABASE_URL=postgresql://localhost/pid_scope in .env (otherwise SQLite is used)."

# The model file is not in git.
weights=$(uv run python -c "from pid_scope.config import load_settings; print(load_settings().weights)")
[ -f "$weights" ] || echo "Warning: model file missing: $weights (drawings will fail until it is in place)."

# Classmates on the same Wi-Fi open http://<this Mac's IP>:8000 (set ACCESS_CODE in .env first).
exec uv run uvicorn pid_scope.web.app:create_app --factory --host 0.0.0.0 --port 8000
