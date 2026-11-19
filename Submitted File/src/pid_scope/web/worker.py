"""Background processing of drawings (FR-03, FR-08, NFR-04).

One worker thread inside the web app takes drawings from a queue, one at a
time, and runs the core on them. Web requests never wait for the model.

Why a thread and not a separate job service: detection and tag reading take
about 5 s per drawing on the Mac, with six-user responsiveness measured separately using a processing stand-in. A
crash or restart is handled at start-up (drawings.recover_after_restart).
When the queue is idle, the worker deletes old sessions (FR-23).
"""

import hashlib
import logging
import queue
import threading
from collections.abc import Callable
from pathlib import Path

from PIL import Image
from sqlalchemy.orm import sessionmaker

from pid_scope.config import CONFIG_DIR, WebSettings
from pid_scope.core.models import ReadResult
from pid_scope.core.pipeline import INITIAL_STATUS
from pid_scope.web.db import FAILED, IN_REVIEW, PROCESSING, QUEUED, Drawing, ItemRow
from pid_scope.web.drawings import delete_old_sessions

log = logging.getLogger(__name__)

# Reads one page image and returns the tags found on it (core pipeline).
Reader = Callable[[Image.Image], ReadResult]


class Worker:
    def __init__(self, session_factory: sessionmaker, reader: Reader, settings: WebSettings,
                 versions: dict[str, str]):
        self.session_factory = session_factory
        self.reader = reader
        self.settings = settings
        self.versions = versions
        self.jobs: queue.Queue[int] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="drawing-worker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def enqueue(self, drawing_id: int) -> None:
        self.jobs.put(drawing_id)

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                drawing_id = self.jobs.get(timeout=self.settings.cleanup_interval_seconds)
            except queue.Empty:
                self.cleanup()
                continue
            self.process(drawing_id)

    def cleanup(self) -> None:
        try:
            with self.session_factory() as db:
                removed = delete_old_sessions(db, self.settings.data_dir, self.settings.retention_days)
            if removed:
                log.info("deleted %d inactive session(s)", removed)
        except Exception:
            log.exception("cleanup of old sessions failed")

    def process(self, drawing_id: int) -> None:
        """Run the core on one drawing and store the result. Never raises:
        any failure ends as a failed drawing with a message (FR-08, NFR-06)."""
        with self.session_factory() as db:
            drawing = db.get(Drawing, drawing_id)
            if drawing is None or drawing.state != QUEUED:
                return  # deleted by the user, or already handled
            drawing.state = PROCESSING
            db.commit()
            page_image = Path(drawing.page_image)

        log.info("drawing %s: processing", drawing_id)
        try:
            with Image.open(page_image) as image:
                result = self.reader(image.convert("RGB"))
            error = ""
        except Exception as exception:  # noqa: BLE001 - any failure must end in a controlled state
            log.exception("drawing %s: processing failed", drawing_id)
            result, error = None, f"Processing failed: {exception}"

        with self.session_factory() as db:
            drawing = db.get(Drawing, drawing_id)
            if drawing is None:
                return  # the user deleted their data while it was processing
            if error:
                drawing.state, drawing.error = FAILED, error
            else:
                _store_result(drawing, result, self.versions)
                drawing.state = IN_REVIEW
            db.commit()
            log.info("drawing %s: %s", drawing_id, drawing.state)


def _store_result(drawing: Drawing, result: ReadResult, versions: dict[str, str]) -> None:
    drawing.items.clear()
    for item in result.items:
        drawing.items.append(ItemRow(
            number=item.id, item_class=item.item_class, confidence=item.confidence,
            tag_model=item.tag, tag=item.tag,
            xmin=item.box.xmin, ymin=item.box.ymin, xmax=item.box.xmax, ymax=item.box.ymax,
            initial_status=INITIAL_STATUS, status=INITIAL_STATUS,
        ))
    drawing.versions = versions
    drawing.seconds = round(result.seconds, 1)
    drawing.error = ""


def current_versions(weights: Path) -> dict[str, str]:
    """FR-25: short fingerprints of everything that shapes a result, so a result
    can be traced to the exact model file and settings used."""
    def fingerprint(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:12] if path.is_file() else "missing"

    return {"model": fingerprint(weights), "settings": fingerprint(CONFIG_DIR / "settings.toml")}
