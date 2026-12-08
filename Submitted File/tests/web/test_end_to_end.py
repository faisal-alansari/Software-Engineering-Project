"""End to end: one user journey through the whole system.

A 2-page PDF is uploaded and processed by the real background worker thread
and the real core (page rendering, rescaling, tiling, moving boxes back to the
page, merging copies). The YOLO model and OCR engine are deterministic stand-ins; real tag
cropping and KKS parsing still run. No model download or private file is needed.
Then the user excludes one tag, types a tag, approves, exports
and downloads the files.
"""

import csv
import time
from types import SimpleNamespace

import pymupdf
from fastapi.testclient import TestClient

from pid_scope.core import detect_tags, read_tags
from pid_scope.web.app import create_app
from tests.web.conftest import make_settings


class StandInModel:
    """Answers like a YOLO model: one valve tag at the same place in every tile."""

    names = {0: "Control Valve", 1: "Instrument DCS"}

    def predict(self, tiles, **options):
        boxes = SimpleNamespace(xyxy=SimpleNamespace(tolist=lambda: [[100.0, 100.0, 220.0, 160.0]]),
                                cls=SimpleNamespace(tolist=lambda: [0.0]),
                                conf=SimpleNamespace(tolist=lambda: [0.9]))
        return [SimpleNamespace(boxes=boxes) for _ in tiles]


def two_page_pdf() -> bytes:
    document = pymupdf.open()
    for _ in range(2):
        document.new_page(width=300, height=300)  # 1,250 px at 300 DPI: 2 x 2 tiles
    return document.tobytes()


def wait_until_processed(client, seconds=20):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        drawings = client.get("/api/drawings").json()
        if drawings and all(d["state"] not in ("queued", "processing") for d in drawings):
            return drawings
        time.sleep(0.1)
    raise AssertionError("processing did not finish in time")


def test_upload_review_approve_export(tmp_path, monkeypatch):
    monkeypatch.setattr(detect_tags, "load_model", lambda weights: StandInModel())
    monkeypatch.setattr(read_tags, "load_ocr",
                        lambda: lambda crop: SimpleNamespace(txts=["MBV21", "AA421"]))
    app = create_app(make_settings(tmp_path))  # real worker thread and real core

    with TestClient(app) as client:
        # 1. Upload: each PDF page becomes one drawing, processed in the background.
        upload = client.post("/upload", files={"file": ("plant.pdf", two_page_pdf(), "application/pdf")},
                             follow_redirects=False)
        assert upload.status_code == 303
        drawings = sorted(wait_until_processed(client), key=lambda d: d["page_no"])
        assert [(d["page_no"], d["state"]) for d in drawings] == [(1, "in_review"), (2, "in_review")]

        # 2. One tag per tile (4 tiles), moved back to page pixels, every one Include.
        drawing = client.get(f"/api/drawings/{drawings[0]['id']}").json()
        assert sorted(item["box"][:2] for item in drawing["items"]) == \
            [[100, 100], [100, 326], [326, 100], [326, 326]]
        assert {item["status"] for item in drawing["items"]} == {"Include"}
        assert {item["tag"] for item in drawing["items"]} == {"MBV21 AA421"}
        assert {item["tag_model"] for item in drawing["items"]} == {"MBV21 AA421"}
        assert set(drawing["versions"]) == {"model", "settings"}  # FR-25: what produced the result

        # 3. Review: the user excludes one tag and types the KKS of another.
        first, second = drawing["items"][0], drawing["items"][1]
        client.patch(f"/api/items/{first['id']}", json={"status": "Exclude"})
        client.patch(f"/api/items/{second['id']}", json={"tag": "11MBA10 AA101"})

        # 4. Approve and export.
        approved = client.post(f"/api/drawings/{drawing['id']}/approve", json={"missed_equipment_checked": True})
        assert approved.json()["state"] == "approved"
        assert client.post(f"/api/drawings/{drawing['id']}/export").json()["exported"]

        # 5. Downloads: the CSV holds the user's final answers, the PDF one mark per Include item.
        rows = list(csv.DictReader(client.get(f"/drawings/{drawing['id']}/export/csv").text.splitlines()))
        assert sorted(row["status"] for row in rows) == ["Exclude", "Include", "Include", "Include"]
        assert "11MBA10 AA101" in {row["tag"] for row in rows}
        assert {row["file_name"] for row in rows} == {"plant.pdf"}
        pdf = pymupdf.open(stream=client.get(f"/drawings/{drawing['id']}/export/pdf").content, filetype="pdf")
        assert len(pdf) == 1 and len(pdf[0].get_drawings()) == 3

        # The second page is untouched and still waiting for review.
        assert client.get(f"/api/drawings/{drawings[1]['id']}").json()["state"] == "in_review"
