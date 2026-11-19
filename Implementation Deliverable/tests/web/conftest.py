"""Shared set-up for the website tests: a temporary database and data folder,
a fake reader instead of the detector, and a worker that runs jobs at once."""

import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from pid_scope.config import WebSettings
from pid_scope.core.models import Box, Item, ReadResult
from pid_scope.web.app import create_app
from pid_scope.web.worker import Worker


def fake_result(page) -> ReadResult:
    """Three tags, as the detector would return them (no tag text)."""
    items = [Item(1, "Control Valve", Box(10, 10, 40, 40), confidence=0.95),
             Item(2, "Control Valve", Box(60, 10, 90, 40), confidence=0.91),
             Item(3, "Instrument DCS", Box(10, 60, 40, 90), confidence=0.88)]
    return ReadResult(items=items, seconds=0.1)


class InlineWorker(Worker):
    """Runs each job as soon as it is queued, so tests need no waiting."""

    def start(self):
        pass

    def enqueue(self, drawing_id):
        self.process(drawing_id)


class IdleWorker(Worker):
    """Never runs jobs: drawings stay queued (to test the one-upload-at-a-time rule)."""

    def start(self):
        pass


def make_settings(tmp_path: Path, **changes) -> WebSettings:
    values = dict(database_url=f"sqlite:///{tmp_path / 'test.db'}", data_dir=tmp_path / "data",
                  access_code="", session_secret="test-secret", max_upload_mb=2, max_pages=3,
                  retention_days=7, cleanup_interval_seconds=3600)
    values.update(changes)
    return WebSettings(**values)


def png_bytes(size=(120, 100)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, "white").save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture
def settings(tmp_path):
    return make_settings(tmp_path)


@pytest.fixture
def client(settings):
    app = create_app(settings, reader=fake_result, worker_class=InlineWorker)
    with TestClient(app) as test_client:
        yield test_client


def upload_png(client, name="drawing.png", content=None):
    return client.post("/upload", files={"file": (name, content or png_bytes(), "image/png")},
                       follow_redirects=False)


@pytest.fixture
def drawing(client):
    """A processed drawing in review, as the JSON the review screen gets."""
    assert upload_png(client).status_code == 303
    drawing_id = client.get("/api/drawings").json()[0]["id"]
    return client.get(f"/api/drawings/{drawing_id}").json()
