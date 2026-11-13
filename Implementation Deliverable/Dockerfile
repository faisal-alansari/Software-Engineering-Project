# One image for local runs (docker compose) and for Railway.
FROM python:3.14-slim

# uv from PyPI (pinned): more reliable to download than a separate image.
RUN pip install --no-cache-dir uv==0.13.5
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1

WORKDIR /app
# Dependencies first, so code changes do not reinstall them.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY config ./config
COPY prompts ./prompts
COPY src ./src
RUN uv sync --frozen --no-dev

# Uploads, page images and exports. On Railway a volume is mounted here.
ENV DATA_DIR=/data
EXPOSE 8000
# Exactly one process: the background worker runs inside it.
CMD ["sh", "-c", "uv run --no-sync uvicorn pid_scope.web.app:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
