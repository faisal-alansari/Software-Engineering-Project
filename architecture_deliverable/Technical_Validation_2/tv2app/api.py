"""Minimal API: anonymous cookie sessions (ADR-008), PDF upload with transactional job deferral,
status/result retrieval, an interactive status edit, retry, and synchronous exports (ADR-012)."""
import csv
import hashlib
import io
import os
import secrets
import uuid

import fitz
from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from tv2app import config
from tv2app.db import ChangeLog, Drawing, Item, SessionLocal, UserSession, create_all, now
from tv2app.jobs import app as queue_app
from tv2app.jobs import process_drawing

api = FastAPI(title="TV2 integration API")
COOKIE = "pid_session"


@api.on_event("startup")
def startup():
    create_all()
    queue_app.open()


@api.on_event("shutdown")
def shutdown():
    queue_app.close()


@api.exception_handler(OperationalError)
def db_unavailable(request: Request, exc: OperationalError):
    return JSONResponse({"detail": "database unavailable"}, status_code=503)


def session_id(request: Request, response: Response) -> uuid.UUID:
    token = request.cookies.get(COOKIE)
    with SessionLocal.begin() as db:
        s = None
        if token:
            s = db.scalar(select(UserSession).where(
                UserSession.token_hash == hashlib.sha256(token.encode()).hexdigest()))
        if s is None:
            token = secrets.token_urlsafe(32)
            s = UserSession(token_hash=hashlib.sha256(token.encode()).hexdigest())
            db.add(s)
            db.flush()
        s.last_activity = now()
        sid = s.id
    response.set_cookie(COOKIE, token, httponly=True, samesite="lax", path="/", max_age=7 * 86400)
    return sid


def own_drawing(db, drawing_id: uuid.UUID, sid: uuid.UUID) -> Drawing:
    d = db.get(Drawing, drawing_id)
    if d is None or d.session_id != sid:
        raise HTTPException(404, "not found")       # never 403: existence is not revealed
    return d


@api.get("/api/health")
def health():
    with SessionLocal() as db:
        db.execute(select(1))
    return {"status": "ok"}


@api.post("/api/drawings", status_code=201)
async def upload(file: UploadFile = File(...), mode: str = Form("succeed"),
                 fail_after_defer: bool = Form(False), sid: uuid.UUID = Depends(session_id)):
    data = await file.read()
    if len(data) > config.MAX_FILE_BYTES:
        raise HTTPException(413, "file larger than 20 MB")
    if not data.startswith(b"%PDF-"):
        raise HTTPException(415, "only PDF files are accepted")
    try:
        pages = fitz.open(stream=data, filetype="pdf").page_count
    except Exception:
        raise HTTPException(422, "PDF cannot be opened")
    if pages > config.MAX_PAGES:
        raise HTTPException(422, "more than 10 pages")
    folder = config.DATA_ROOT / "sessions" / str(sid)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{uuid.uuid4()}.pdf"
    path.write_bytes(data)
    try:
        with SessionLocal.begin() as db:
            # Drawing rows and their jobs are created in ONE transaction (OQ15): the job is
            # deferred through the same psycopg connection that holds the drawing inserts.
            conn = db.connection().connection.driver_connection
            ids = []
            for p in range(pages):
                d = Drawing(session_id=sid, file_path=str(path), page_no=p,
                            test_mode=mode if config.TEST_MODE else "succeed")
                db.add(d)
                db.flush()
                d.job_id = process_drawing.configure(connection=conn).defer(drawing_id=str(d.id))
                ids.append(str(d.id))
            if fail_after_defer and config.TEST_MODE:
                raise RuntimeError("injected failure after defer")
    except Exception:
        path.unlink(missing_ok=True)                # nothing partial is stored
        raise
    return {"drawing_ids": ids}


@api.get("/api/drawings")
def list_drawings(sid: uuid.UUID = Depends(session_id)):
    with SessionLocal() as db:
        rows = db.scalars(select(Drawing).where(Drawing.session_id == sid)).all()
        return [{"id": str(d.id), "status": d.status, "error": d.error} for d in rows]


@api.get("/api/drawings/{drawing_id}")
def get_drawing(drawing_id: uuid.UUID, sid: uuid.UUID = Depends(session_id)):
    with SessionLocal() as db:
        d = own_drawing(db, drawing_id, sid)
        return {"id": str(d.id), "status": d.status, "error": d.error, "page_no": d.page_no}


@api.get("/api/drawings/{drawing_id}/items")
def get_items(drawing_id: uuid.UUID, sid: uuid.UUID = Depends(session_id)):
    with SessionLocal() as db:
        own_drawing(db, drawing_id, sid)
        items = db.scalars(select(Item).where(Item.drawing_id == drawing_id)).all()
        return [{"id": str(i.id), "project_type": i.project_type, "bbox_px": i.bbox_px,
                 "system_status": i.system_status, "final_status": i.final_status,
                 "rule_id": i.rule_id} for i in items]


class StatusEdit(BaseModel):
    final_status: str


@api.patch("/api/drawings/{drawing_id}/items/{item_id}")
def edit_item(drawing_id: uuid.UUID, item_id: uuid.UUID, body: StatusEdit,
              sid: uuid.UUID = Depends(session_id)):
    if body.final_status not in ("Include", "Exclude"):
        raise HTTPException(422, "status must be Include or Exclude")
    with SessionLocal.begin() as db:                 # edit and change log in one transaction
        own_drawing(db, drawing_id, sid)
        item = db.get(Item, item_id)
        if item is None or item.drawing_id != drawing_id:
            raise HTTPException(404, "not found")
        db.add(ChangeLog(item_id=item.id, field="final_status", old=item.final_status, new=body.final_status))
        item.final_status = body.final_status
    return {"id": str(item_id), "final_status": body.final_status}


@api.post("/api/drawings/{drawing_id}/retry")
def retry(drawing_id: uuid.UUID, sid: uuid.UUID = Depends(session_id)):
    with SessionLocal.begin() as db:
        d = own_drawing(db, drawing_id, sid)
        if d.status != "Failed":
            raise HTTPException(409, f"cannot retry a drawing in state {d.status}")
        d.status, d.error, d.test_mode = "Queued", None, "succeed"
        conn = db.connection().connection.driver_connection
        d.job_id = process_drawing.configure(connection=conn).defer(drawing_id=str(d.id))
    return {"id": str(drawing_id), "status": "Queued"}


def _export_items(db, drawing_id, sid):
    d = own_drawing(db, drawing_id, sid)
    if d.status != "In review":
        raise HTTPException(409, "drawing has no results")
    return d, db.scalars(select(Item).where(Item.drawing_id == drawing_id)).all()


@api.get("/api/drawings/{drawing_id}/export.csv")
def export_csv(drawing_id: uuid.UUID, sid: uuid.UUID = Depends(session_id)):
    with SessionLocal() as db:
        _, items = _export_items(db, drawing_id, sid)
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["item_id", "type", "kks", "system_status", "final_status", "rule_id", "x0", "y0", "x1", "y1"])
        for i in items:
            w.writerow([i.id, i.project_type, i.kks or "", i.system_status, i.final_status or "", i.rule_id, *i.bbox_px])
    return Response(buf.getvalue(), media_type="text/csv")


@api.get("/api/drawings/{drawing_id}/export.pdf")
def export_pdf(drawing_id: uuid.UUID, sid: uuid.UUID = Depends(session_id)):
    """Annotated copy of the original page: vector marks, pixel -> PDF point (ADR-010)."""
    with SessionLocal() as db:
        d, items = _export_items(db, drawing_id, sid)
        src = fitz.open(d.file_path)
        out = fitz.open()
        out.insert_pdf(src, from_page=d.page_no, to_page=d.page_no)
        page = out[0]
        s = 72 / (d.render_dpi or config.RENDER_DPI)
        for i in items:
            r = fitz.Rect(*[v * s for v in i.bbox_px]) * page.derotation_matrix
            page.draw_oval(r, color=(0, 0.6, 0), width=1.5)
        data = out.tobytes(garbage=3, deflate=True)
    return Response(data, media_type="application/pdf")
