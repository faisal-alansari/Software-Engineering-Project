"""Web addresses of the site: HTML pages and a small JSON API for the review screen.

Routes only read the request, call drawings.py / review.py and shape the
answer. The rules of the site live in those two files.
"""

import hmac
import logging
import secrets
from collections.abc import Iterator
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from pid_scope.web import drawings, review
from pid_scope.web.db import Drawing, ItemRow
from pid_scope.web.drawings import ActionError
from pid_scope.web.files import UploadError

log = logging.getLogger(__name__)
router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

STATE_LABELS = {"queued": "Queued", "processing": "Processing", "in_review": "In review",
                "approved": "Approved", "failed": "Failed"}
templates.env.globals["state_label"] = STATE_LABELS.get


# ---------- shared helpers ----------

def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as db:
        yield db


def session_id(request: Request, db: Session = Depends(get_db)) -> str:
    """The anonymous session of this browser; created on first visit."""
    sid = request.session.get("sid")
    if not sid:
        sid = secrets.token_hex(16)
        request.session["sid"] = sid
    drawings.touch_session(db, sid)
    return sid


def error_response(message: str, status_code: int) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=status_code)


def action_error_handler(request: Request, error: ActionError):
    if request.url.path.startswith("/api/"):
        return error_response(error.message, error.status_code)
    return templates.TemplateResponse(request, "message.html", {"message": error.message},
                                      status_code=error.status_code)


def drawing_summary(drawing: Drawing) -> dict:
    return {"id": drawing.id, "file_name": drawing.upload.file_name, "page_no": drawing.page_no,
            "state": drawing.state, "state_label": STATE_LABELS[drawing.state], "error": drawing.error}


def item_out(item: ItemRow) -> dict:
    return {"id": item.id, "number": item.number, "item_class": item.item_class, "confidence": item.confidence,
            "tag": item.tag, "tag_model": item.tag_model,
            "box": [item.xmin, item.ymin, item.xmax, item.ymax], "initial_status": item.initial_status,
            "status": item.status, "changed_by_user": item.changed_by_user, "hidden": item.hidden}


def drawing_detail(drawing: Drawing) -> dict:
    return {**drawing_summary(drawing), "width": drawing.width, "height": drawing.height,
            "versions": drawing.versions, "seconds": drawing.seconds,
            "exported": drawing.exported_at is not None, "export_outdated": drawing.export_outdated,
            "counts": vars(review.counts(drawing)), "items": [item_out(item) for item in drawing.items]}


# ---------- access code, health ----------

@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": ""})


@router.post("/login")
def login(request: Request, code: str = Form("")):
    expected = request.app.state.settings.access_code
    if expected and hmac.compare_digest(code.encode(), expected.encode()):
        request.session["authorized"] = True
        return RedirectResponse("/", status_code=303)
    log.warning("wrong access code entered")
    return templates.TemplateResponse(request, "login.html", {"error": "Wrong access code."}, status_code=401)


@router.get("/health")
def health(db: Session = Depends(get_db)):
    """For a quick check: the app runs and the database answers."""
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


# ---------- upload and drawing list ----------

@router.get("/")
def index(request: Request, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    return _index_page(request, db, sid)


def _index_page(request: Request, db: Session, sid: str, error: str = "", status_code: int = 200):
    settings = request.app.state.settings
    return templates.TemplateResponse(
        request, "index.html",
        {"drawings": drawings.list_drawings(db, sid), "error": error, "max_upload_mb": settings.max_upload_mb,
         "max_pages": settings.max_pages, "retention_days": settings.retention_days},
        status_code=status_code)


@router.post("/upload")
async def upload(request: Request, file: UploadFile = File(...), sid: str = Depends(session_id),
                 db: Session = Depends(get_db)):
    settings = request.app.state.settings
    # Read one byte more than allowed, so an oversized file is noticed without reading all of it.
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    try:
        created = drawings.create_upload(db, sid, file.filename or "upload", content, settings,
                                         request.app.state.core_settings)
    except (ActionError, UploadError) as error:
        message = error.message if isinstance(error, ActionError) else str(error)
        status = error.status_code if isinstance(error, ActionError) else 422
        log.info("upload rejected: %s", message)
        return _index_page(request, db, sid, message, status)
    for drawing in created:
        request.app.state.worker.enqueue(drawing.id)
    return RedirectResponse("/", status_code=303)


@router.post("/delete-my-data")
def delete_my_data(request: Request, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    drawings.delete_session_data(db, sid, request.app.state.settings.data_dir)
    request.session.pop("sid", None)  # the next visit starts a fresh, empty session
    return RedirectResponse("/", status_code=303)


@router.get("/api/drawings")
def api_list(sid: str = Depends(session_id), db: Session = Depends(get_db)):
    """Polled by the drawing list while something is queued or processing (FR-03)."""
    return [drawing_summary(drawing) for drawing in drawings.list_drawings(db, sid)]


@router.post("/api/drawings/{drawing_id}/retry")
def api_retry(request: Request, drawing_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    drawing = drawings.retry(db, sid, drawing_id)
    request.app.state.worker.enqueue(drawing.id)
    return drawing_summary(drawing)


# ---------- review screen ----------

@router.get("/drawings/{drawing_id}")
def review_page(request: Request, drawing_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    drawing = drawings.get_drawing(db, sid, drawing_id)
    # The screen uses the same class colours as the exported PDF (config/settings.toml [export]).
    core_settings = request.app.state.core_settings
    colours = {name: _css_colour(rgb) for name, rgb in core_settings.class_colours.items()}
    return templates.TemplateResponse(request, "review.html",
                                      {"drawing": drawing, "class_colours": colours,
                                       "default_colour": _css_colour(core_settings.default_colour)})


def _css_colour(rgb: tuple[float, float, float]) -> str:
    red, green, blue = (round(255 * part) for part in rgb)
    return f"rgb({red}, {green}, {blue})"


@router.get("/drawings/{drawing_id}/image")
def page_image(drawing_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    return FileResponse(drawings.get_drawing(db, sid, drawing_id).page_image, media_type="image/png")


@router.get("/drawings/{drawing_id}/export/{kind}")
def download_export(drawing_id: int, kind: str, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    drawing = drawings.get_drawing(db, sid, drawing_id)
    path = review.export_file(drawing, kind)
    # Stored as "original_page1_annotated.pdf"; downloaded under the user's own file name.
    ending = path.name.split("_", 2)[-1]
    name = f"{Path(drawing.upload.file_name).stem}_page{drawing.page_no}_{ending}"
    return FileResponse(path, filename=name)


@router.get("/api/drawings/{drawing_id}")
def api_drawing(drawing_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    return drawing_detail(drawings.get_drawing(db, sid, drawing_id))


class ItemChange(BaseModel):
    status: str | None = None
    tag: str | None = None
    hidden: bool | None = None


@router.patch("/api/items/{item_id}")
def api_update_item(item_id: int, change: ItemChange, sid: str = Depends(session_id),
                    db: Session = Depends(get_db)):
    item = review.update_item(db, sid, item_id, status=change.status, tag=change.tag, hidden=change.hidden)
    return item_out(item)


@router.get("/api/items/{item_id}/changes")
def api_item_changes(item_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    item = review.get_item(db, sid, item_id)
    return [{"field": c.field, "old": c.old, "new": c.new, "at": c.at.isoformat()} for c in item.changes]


class Approval(BaseModel):
    missed_equipment_checked: bool = False


@router.post("/api/drawings/{drawing_id}/approve")
def api_approve(drawing_id: int, body: Approval, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    return drawing_detail(review.approve(db, sid, drawing_id, body.missed_equipment_checked))


@router.post("/api/drawings/{drawing_id}/reopen")
def api_reopen(drawing_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    return drawing_detail(review.reopen(db, sid, drawing_id))


@router.post("/api/drawings/{drawing_id}/export")
def api_export(request: Request, drawing_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    review.export(db, sid, drawing_id, request.app.state.core_settings)
    return drawing_detail(drawings.get_drawing(db, sid, drawing_id))
