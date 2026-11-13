"""Builds the website: settings, database, worker, routes, access code.

Start it with:  uv run uvicorn pid_scope.web.app:create_app --factory --reload
The core is used only through the `reader` function made here, so the
core never depends on the website.
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from pid_scope import config
from pid_scope.config import WebSettings
from pid_scope.core.models import Settings
from pid_scope.core.pipeline import process_page
from pid_scope.web import routes
from pid_scope.web.db import make_session_factory
from pid_scope.web.drawings import ActionError, recover_after_restart
from pid_scope.web.worker import Reader, Worker, current_versions

WEB_DIR = Path(__file__).parent
# Pages anyone may open without the access code.
OPEN_PATHS = ("/login", "/health", "/static/")

log = logging.getLogger(__name__)


def core_reader(settings: WebSettings, core_settings: Settings) -> tuple[Reader, str]:
    """The core pipeline as one function: page image in, items with decisions out."""
    spec = config.load_models()[settings.model]
    prompt = config.load_prompt()
    prefixes = config.load_tag_prefixes()

    def read(page):
        # The key is read per drawing, so a missing key fails one drawing with a
        # clear message instead of stopping the whole website.
        return process_page(page, spec, core_settings, prompt, config.get_api_key(), prefixes)

    return read, spec.openrouter_id


def create_app(settings: WebSettings | None = None, reader: Reader | None = None,
               worker_class: type[Worker] = Worker) -> FastAPI:
    """Tests pass their own settings, a fake reader and an inline worker."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = settings or config.load_web_settings()
    core_settings = config.load_settings()
    model_id = settings.model
    if reader is None:
        reader, model_id = core_reader(settings, core_settings)

    settings.data_dir.mkdir(parents=True, exist_ok=True)
    session_factory = make_session_factory(settings.database_url)
    worker = worker_class(session_factory, reader, settings, current_versions(model_id))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        with session_factory() as db:
            for drawing_id in recover_after_restart(db):
                worker.enqueue(drawing_id)
        worker.cleanup()
        worker.start()
        log.info("website started (access code %s)", "on" if settings.access_code else "off")
        yield
        worker.stop()

    app = FastAPI(title="P&ID Scope", lifespan=lifespan)
    app.state.settings = settings
    app.state.core_settings = core_settings
    app.state.session_factory = session_factory
    app.state.worker = worker

    @app.middleware("http")
    async def require_access_code(request: Request, call_next):
        """Only people who know the access code can use the site (protects the model credit)."""
        if settings.access_code and not request.session.get("authorized") \
                and not request.url.path.startswith(OPEN_PATHS):
            if request.url.path.startswith("/api/"):
                return routes.error_response("Please enter the access code.", 401)
            return RedirectResponse("/login", status_code=303)
        return await call_next(request)

    # Added after the access check, so it runs first and the check can read the session.
    app.add_middleware(SessionMiddleware, secret_key=settings.session_secret, same_site="lax",
                       max_age=settings.retention_days * 24 * 3600)
    app.mount("/static", StaticFiles(directory=WEB_DIR / "static"), name="static")
    app.include_router(routes.router)
    app.add_exception_handler(ActionError, routes.action_error_handler)
    return app
