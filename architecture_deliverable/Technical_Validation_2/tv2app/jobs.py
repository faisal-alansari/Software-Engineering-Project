"""Procrastinate app, the process_drawing task, the per-drawing time limit and stalled-job recovery."""
import os
import threading
import time
import uuid

import fitz
import procrastinate
from procrastinate.jobs import Status
from sqlalchemy import select

from tv2app import config
from tv2app.db import Drawing, Item, SessionLocal

app = procrastinate.App(connector=procrastinate.PsycopgConnector(conninfo=config.CONNINFO))


def set_status(drawing_id, status, error=None):
    with SessionLocal.begin() as db:
        d = db.get(Drawing, uuid.UUID(drawing_id))
        d.status, d.error = status, error


class Watchdog:
    """Enforces the per-drawing time limit. A sync pipeline step cannot be interrupted safely
    inside Python, so on expiry the drawing is marked Failed and the worker process exits;
    the process supervisor restarts it and stalled-job recovery closes the Procrastinate job."""

    def __init__(self, drawing_id, limit_s):
        self._timer = threading.Timer(limit_s, self._expire, args=(drawing_id,))
        self._timer.daemon = True

    def _expire(self, drawing_id):
        try:
            set_status(drawing_id, "Failed", "timed out")
        except Exception:
            pass    # database down or drawing deleted: heartbeat recovery marks it Failed after restart
        finally:
            os._exit(70)

    def __enter__(self):
        self._timer.start()

    def __exit__(self, *exc):
        self._timer.cancel()


def stub_pipeline(d: Drawing):
    """Real PyMuPDF render of the page, then a controllable stand-in for the AI pipeline."""
    page = fitz.open(d.file_path)[d.page_no]
    pix = page.get_pixmap(dpi=config.RENDER_DPI, colorspace=fitz.csGRAY)
    out_png = os.path.join(os.path.dirname(d.file_path), f"{d.id}.png")
    pix.save(out_png)
    mode = d.test_mode if config.TEST_MODE else "succeed"
    if mode == "raise":
        raise RuntimeError("detector failed (injected)")
    if mode == "hang":
        while True:
            time.sleep(1)
    if mode.startswith("slow"):
        time.sleep(float(mode[4:] or 30))
    # 200 synthetic items on a grid (Phase 3: 50-300 symbols per page)
    w, h = pix.width, pix.height
    return [{"project_type": "manual_valve", "bbox_px": [x, y, x + 60, y + 40],
             "system_status": "Review", "rule_id": "R09"}
            for x in range(200, w - 200, max(1, (w - 400) // 20))[:20]
            for y in range(200, h - 200, max(1, (h - 400) // 10))[:10]], config.RENDER_DPI


@app.task(name="process_drawing", queue="drawings")
def process_drawing(drawing_id: str):
    with SessionLocal.begin() as db:
        d = db.get(Drawing, uuid.UUID(drawing_id))
        if d is None or d.status not in ("Queued",):
            return
        d.status = "Processing"
    try:
        with Watchdog(drawing_id, config.TIME_LIMIT_S):
            items, dpi = stub_pipeline(d)
        with SessionLocal.begin() as db:   # results and status change in one transaction
            for it in items:
                db.add(Item(drawing_id=d.id, **it))
            dd = db.get(Drawing, d.id)
            dd.status, dd.render_dpi, dd.error = "In review", dpi, None
    except Exception as e:  # no automatic retry (ADR-004): the user retries or reviews manually
        set_status(drawing_id, "Failed", str(e)[:200])


async def recover_stalled_async():
    """Drawings whose job belongs to a worker without a recent heartbeat -> Failed."""
    stalled = await app.job_manager.get_stalled_jobs(seconds_since_heartbeat=config.STALL_HEARTBEAT_S)
    n = 0
    for job in stalled:
        with SessionLocal.begin() as db:
            d = db.scalar(select(Drawing).where(Drawing.job_id == job.id))
            if d is not None and d.status == "Processing":
                d.status, d.error = "Failed", "worker stopped during processing"
        await app.job_manager.finish_job_by_id_async(job.id, Status.FAILED, delete_job=False)
        n += 1
    return n


@app.periodic(cron="* * * * * */10")
@app.task(name="recover_stalled", queue="maintenance", queueing_lock="recover_stalled")
async def recover_stalled(timestamp: int):
    await recover_stalled_async()
