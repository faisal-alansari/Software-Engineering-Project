"""Upload, background processing and failures (FR-01 to FR-03, FR-08, FR-21 to FR-23)."""

from dataclasses import replace
from datetime import timedelta

import pymupdf
from fastapi.testclient import TestClient

from pid_scope.config import load_settings
from pid_scope.core import detect_tags
from pid_scope.web.app import create_app
from pid_scope.web.db import FAILED, PROCESSING, Drawing, UserSession, now
from pid_scope.web.drawings import delete_old_sessions, recover_after_restart
from tests.web.conftest import IdleWorker, InlineWorker, fake_result, upload_png


def test_upload_is_processed_and_ready_for_review(drawing):
    assert drawing["state"] == "in_review"
    # Every found tag starts as Include; the detector's confidence is kept.
    assert [item["status"] for item in drawing["items"]] == ["Include", "Include", "Include"]
    assert [item["item_class"] for item in drawing["items"]] == ["Control Valve", "Control Valve", "Instrument DCS"]
    assert drawing["items"][0]["confidence"] == 0.95
    # FR-25: every result records what produced it.
    assert set(drawing["versions"]) == {"model", "settings"}


def test_each_pdf_page_becomes_a_drawing(client):
    document = pymupdf.open()
    for _ in range(2):
        document.new_page(width=200, height=150)
    response = client.post("/upload", files={"file": ("two.pdf", document.tobytes(), "application/pdf")},
                           follow_redirects=False)
    assert response.status_code == 303
    assert sorted(d["page_no"] for d in client.get("/api/drawings").json()) == [1, 2]


def test_wrong_file_type_is_rejected(client, settings):
    response = upload_png(client, name="notes.txt", content=b"hello")
    assert response.status_code == 422 and "Only PDF, PNG and JPG" in response.text
    assert client.get("/api/drawings").json() == []


def test_too_large_file_is_rejected(client):
    response = upload_png(client, content=b"x" * (2 * 1024 * 1024 + 10))
    assert response.status_code == 422 and "larger than 2 MB" in response.text


def test_broken_file_is_rejected_and_nothing_is_stored(client, settings):
    response = upload_png(client, name="broken.png", content=b"not really a png")
    assert response.status_code == 422 and "could not be read" in response.text
    assert client.get("/api/drawings").json() == []
    assert not list((settings.data_dir / "sessions").rglob("*.png"))


def test_too_many_pages_are_rejected(client):
    document = pymupdf.open()
    for _ in range(4):  # the test limit is 3
        document.new_page()
    response = client.post("/upload", files={"file": ("big.pdf", document.tobytes(), "application/pdf")})
    assert response.status_code == 422 and "at most 3" in response.text


def test_one_upload_at_a_time(settings):
    app = create_app(settings, reader=fake_result, worker_class=IdleWorker)
    with TestClient(app) as client:
        assert upload_png(client).status_code == 303
        second = upload_png(client)
    assert second.status_code == 409 and "still being processed" in second.text


def test_detector_failure_fails_the_drawing_and_retry_works(settings):
    calls = {"count": 0}

    def flaky_reader(page):
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("out of memory")
        return fake_result(page)

    app = create_app(settings, reader=flaky_reader, worker_class=InlineWorker)
    with TestClient(app) as client:
        upload_png(client)
        failed = client.get("/api/drawings").json()[0]
        assert failed["state"] == "failed" and "out of memory" in failed["error"]
        retried = client.post(f"/api/drawings/{failed['id']}/retry")
        assert retried.status_code == 200
        assert client.get(f"/api/drawings/{failed['id']}").json()["state"] == "in_review"


def test_unexpected_error_ends_in_failed_drawing_not_a_crash(settings):
    def broken_reader(page):
        raise RuntimeError("bad image")

    app = create_app(settings, reader=broken_reader, worker_class=InlineWorker)
    with TestClient(app) as client:
        upload_png(client)
        drawing = client.get("/api/drawings").json()[0]
        assert drawing["state"] == "failed" and "bad image" in drawing["error"]
        assert client.get("/health").json() == {"status": "ok"}


def test_only_failed_drawings_can_be_retried(client, drawing):
    response = client.post(f"/api/drawings/{drawing['id']}/retry")
    assert response.status_code == 409


def test_restart_marks_interrupted_drawing_failed(client, drawing):
    factory = client.app.state.session_factory
    with factory() as db:
        db.get(Drawing, drawing["id"]).state = PROCESSING
        db.commit()
        assert recover_after_restart(db) == []
        assert db.get(Drawing, drawing["id"]).state == FAILED


def test_delete_my_data_removes_rows_and_files(client, drawing, settings):
    assert list((settings.data_dir / "sessions").rglob("*.png"))
    response = client.post("/delete-my-data", follow_redirects=False)
    assert response.status_code == 303
    assert client.get("/api/drawings").json() == []
    assert not list((settings.data_dir / "sessions").rglob("*.png"))


def test_inactive_sessions_are_deleted(client, drawing, settings):
    factory = client.app.state.session_factory
    with factory() as db:
        for row in db.query(UserSession):
            row.last_active_at = now() - timedelta(days=8)
        db.commit()
        assert delete_old_sessions(db, settings.data_dir, retention_days=7) == 1
        assert db.query(Drawing).count() == 0


def test_missing_model_file_fails_the_drawing_with_a_clear_message(settings, monkeypatch, tmp_path):
    # The real core pipeline, with the model file pointing nowhere.
    detect_tags.load_model.cache_clear()
    real_settings = load_settings()
    monkeypatch.setattr("pid_scope.web.app.config.load_settings",
                        lambda: replace(real_settings, weights=str(tmp_path / "missing.pt")))
    app = create_app(settings, worker_class=InlineWorker)
    with TestClient(app) as client:
        upload_png(client)
        drawing = client.get("/api/drawings").json()[0]
        assert client.get("/health").json() == {"status": "ok"}
    assert drawing["state"] == "failed" and "Model file not found" in drawing["error"]
