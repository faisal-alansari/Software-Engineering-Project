"""End to end: one user journey through the whole system.

A 2-page PDF is uploaded and processed by the real background worker thread
and the real core (page rendering, tiles, model reply parsing, merging,
criteria rules). Only the network is faked: every model call gets the same
prepared reply, so the test is free and gives the same result every time.
Then the user resolves Review, approves, exports and downloads the files.
"""

import csv
import json
import time

import httpx
import pymupdf
from fastapi.testclient import TestClient

from pid_scope.core import model_adapter
from pid_scope.web.app import create_app
from tests.web.conftest import make_settings

# What the model "sees" on every page: boxes in its format (0-1000, y before x).
MODEL_REPLY = {"items": [
    {"id": 1, "class": "valve", "box": [100, 100, 200, 200], "tag": "GH-10001"},       # gate valve -> Include
    {"id": 2, "class": "valve", "box": [100, 400, 200, 500], "tag": "KL-20002"},       # check valve -> Exclude
    {"id": 3, "class": "instrumentation", "box": [500, 100, 600, 200], "tag": ""},     # no tag -> Review
]}


def model_answer(url, **kwargs):
    body = {"choices": [{"message": {"content": json.dumps(MODEL_REPLY)}}], "usage": {"cost": 0.002}}
    return httpx.Response(200, json=body)


def two_page_pdf() -> bytes:
    document = pymupdf.open()
    for _ in range(2):
        document.new_page(width=300, height=300)  # small page: one tile per page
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
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setattr(model_adapter.httpx, "post", model_answer)
    app = create_app(make_settings(tmp_path, model="gemini38_flash"))  # real worker thread and real core

    with TestClient(app) as client:
        # 1. Upload: each PDF page becomes one drawing, processed in the background.
        upload = client.post("/upload", files={"file": ("plant.pdf", two_page_pdf(), "application/pdf")},
                             follow_redirects=False)
        assert upload.status_code == 303
        drawings = sorted(wait_until_processed(client), key=lambda d: d["page_no"])
        assert [(d["page_no"], d["state"]) for d in drawings] == [(1, "in_review"), (2, "in_review")]

        # 2. The core's decisions arrive with rule IDs and reasons.
        drawing = client.get(f"/api/drawings/{drawings[0]['id']}").json()
        by_tag = {item["tag"]: item for item in drawing["items"]}
        assert {tag: item["status"] for tag, item in by_tag.items()} == \
            {"GH-10001": "Include", "KL-20002": "Exclude", "": "Review"}
        assert all(item["rule_ids"] and item["reason"] for item in drawing["items"])
        assert drawing["cost_usd"] > 0 and drawing["versions"]["model"] == "google/gemini-3.8-flash"

        # 3. Review: the user resolves the Review item and corrects the check valve.
        client.patch(f"/api/items/{by_tag['']['id']}", json={"status": "Include", "tag": "PI-5"})
        client.patch(f"/api/items/{by_tag['KL-20002']['id']}", json={"status": "Include"})

        # 4. Approve and export.
        approved = client.post(f"/api/drawings/{drawing['id']}/approve", json={"missed_equipment_checked": True})
        assert approved.json()["state"] == "approved"
        assert client.post(f"/api/drawings/{drawing['id']}/export").json()["exported"]

        # 5. Downloads: the CSV holds the user's final answers, the PDF one mark per Include item.
        rows = list(csv.DictReader(client.get(f"/drawings/{drawing['id']}/export/csv").text.splitlines()))
        assert sorted((row["tag"], row["status"]) for row in rows) == \
            [("GH-10001", "Include"), ("KL-20002", "Include"), ("PI-5", "Include")]
        assert {row["file_name"] for row in rows} == {"plant.pdf"}
        pdf = pymupdf.open(stream=client.get(f"/drawings/{drawing['id']}/export/pdf").content, filetype="pdf")
        assert len(pdf) == 1 and len(pdf[0].get_drawings()) == 3

        # The second page is untouched and still waiting for review.
        assert client.get(f"/api/drawings/{drawings[1]['id']}").json()["state"] == "in_review"
