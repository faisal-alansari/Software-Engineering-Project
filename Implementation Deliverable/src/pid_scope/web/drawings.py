"""Uploads and drawings: create, list, retry, delete (FR-01 to FR-03, FR-21 to FR-23).

These functions hold the website's rules and are called by routes.py. They
take a database session and the user's session id, so every read and
write is limited to that user's own data (NFR-05).
"""

import logging
from datetime import timedelta
from pathlib import Path

from PIL import Image
from sqlalchemy import select
from sqlalchemy.orm import Session

from pid_scope.config import WebSettings
from pid_scope.core.models import Settings
from pid_scope.web import files
from pid_scope.web.db import FAILED, PROCESSING, QUEUED, Drawing, Upload, UserSession, now

log = logging.getLogger(__name__)


class ActionError(Exception):
    """A request that is not allowed now. Shown to the user as a clear message."""

    def __init__(self, message: str, status_code: int = 409):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFound(ActionError):
    def __init__(self, what: str = "Drawing"):
        super().__init__(f"{what} not found.", 404)


def touch_session(db: Session, session_id: str) -> None:
    """Create the session row on first use and record activity (for FR-23)."""
    row = db.get(UserSession, session_id)
    if row is None:
        db.add(UserSession(id=session_id))
    else:
        row.last_active_at = now()
    db.commit()


def create_upload(db: Session, session_id: str, file_name: str, content: bytes, settings: WebSettings,
                  core_settings: Settings) -> list[Drawing]:
    """Store an uploaded file and queue one drawing per page (FR-01, FR-02)."""
    # FR-01: one upload at a time per session, so one user cannot fill the queue.
    busy = db.scalar(select(Drawing.id).where(Drawing.session_id == session_id,
                                              Drawing.state.in_((QUEUED, PROCESSING))).limit(1))
    if busy is not None:
        raise ActionError("Your previous drawing is still being processed. Please wait until it is done.")
    suffix = files.check_upload(file_name, content, settings.max_upload_mb)

    upload = Upload(session_id=session_id, file_name=Path(file_name).name[:255], stored_path="")
    db.add(upload)
    db.flush()  # gives the upload its id, used in the folder name
    folder = files.upload_dir(settings.data_dir, session_id, upload.id)
    try:
        original, page_paths = files.save_upload(folder, suffix, content, core_settings.pdf_dpi,
                                                 core_settings.max_page_px, settings.max_pages)
    except files.UploadError:
        # A rejected upload stores nothing: no rows, no files.
        db.rollback()
        files.remove_tree(folder)
        raise
    upload.stored_path = str(original)
    drawings = []
    for page_no, page_path in enumerate(page_paths, start=1):
        with Image.open(page_path) as image:
            width, height = image.size
        drawing = Drawing(upload=upload, session_id=session_id, page_no=page_no, page_image=str(page_path),
                          width=width, height=height, state=QUEUED)
        db.add(drawing)
        drawings.append(drawing)
    db.commit()
    log.info("upload %s: %d page(s) queued for session %s", upload.id, len(drawings), session_id[:8])
    return drawings


def list_drawings(db: Session, session_id: str) -> list[Drawing]:
    return list(db.scalars(select(Drawing).where(Drawing.session_id == session_id)
                           .order_by(Drawing.created_at.desc(), Drawing.page_no)))


def get_drawing(db: Session, session_id: str, drawing_id: int) -> Drawing:
    """The drawing, only if it belongs to this session (otherwise "not found")."""
    drawing = db.get(Drawing, drawing_id)
    if drawing is None or drawing.session_id != session_id:
        raise NotFound()
    return drawing


def retry(db: Session, session_id: str, drawing_id: int) -> Drawing:
    """FR-21: a failed drawing can be processed again."""
    drawing = get_drawing(db, session_id, drawing_id)
    if drawing.state != FAILED:
        raise ActionError("Only a failed drawing can be retried.")
    drawing.state, drawing.error = QUEUED, ""
    db.commit()
    return drawing


def delete_session_data(db: Session, session_id: str, data_dir: Path) -> None:
    """FR-22: remove all of this session's rows and files now."""
    row = db.get(UserSession, session_id)
    if row is not None:
        db.delete(row)  # uploads, drawings, items and changes go with it
        db.commit()
    files.remove_tree(files.session_dir(data_dir, session_id))
    log.info("session %s deleted its data", session_id[:8])


def delete_old_sessions(db: Session, data_dir: Path, retention_days: int) -> int:
    """FR-23: delete sessions with no activity for `retention_days` days."""
    limit = now() - timedelta(days=retention_days)
    old = list(db.scalars(select(UserSession).where(UserSession.last_active_at < limit)))
    for row in old:
        delete_session_data(db, row.id, data_dir)
    return len(old)


def recover_after_restart(db: Session) -> list[int]:
    """At start-up: a drawing left "processing" by a crash or restart is marked
    failed (the user can retry); queued drawings are returned to be queued again."""
    for drawing in db.scalars(select(Drawing).where(Drawing.state == PROCESSING)):
        drawing.state, drawing.error = FAILED, "Processing was interrupted by a server restart. Please retry."
    db.commit()
    return list(db.scalars(select(Drawing.id).where(Drawing.state == QUEUED).order_by(Drawing.created_at)))
