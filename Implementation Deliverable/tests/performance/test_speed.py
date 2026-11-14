"""Performance at real drawing size (NFR-01 to NFR-04). Free: no model calls.

- NFR-01/02/04: 6 users review and export full-size drawings (7168 x 4561 px,
  120 items) on a real running server while another drawing is being
  processed. 95% of actions must answer within 3 s, exports included.
- NFR-03: the core's own work on a full-size page (resize, 28 tiles, reply
  parsing, merging, rules) must leave most of the 3-minute budget to the
  model. The model's own time is measured in the evaluation (about 15 s).

Run with `-s` to see the measured times.
"""

import io
import json
import socket
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest
import uvicorn
from PIL import Image

from pid_scope import config
from pid_scope.core import model_adapter
from pid_scope.core.criteria_rules import decide_all
from pid_scope.core.models import Box, CallStats, Item, ReadResult
from pid_scope.core.pipeline import process_page
from pid_scope.web.app import create_app
from tests.web.conftest import make_settings

WIDTH, HEIGHT = 7168, 4561        # the synthetic drawings' size
USERS = 6                         # NFR-01
LIMIT_SECONDS = 3.0               # NFR-02
TAGS = ["GH-1", "KL-2", "AV-3", "", "CV-4", "UV-5"]  # Include, Exclude, Include, Review, Include, Include


def full_size_png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (WIDTH, HEIGHT), "white").save(buffer, format="PNG")
    return buffer.getvalue()


def items_like_a_real_drawing(count=120) -> list[Item]:
    items = []
    for n in range(count):
        x, y = 200 + (n % 15) * 450, 200 + (n // 15) * 500
        items.append(Item(n + 1, "valve", Box(x, y, x + 60, y + 60), TAGS[n % len(TAGS)]))
    return items


def run_server(app) -> tuple[uvicorn.Server, str]:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    return server, f"http://127.0.0.1:{port}"


def p95(values):
    return statistics.quantiles(values, n=20)[18]


def test_six_users_stay_fast_while_a_drawing_is_processed(tmp_path):
    prefixes = config.load_tag_prefixes()
    slow = threading.Event()

    def reader(page):
        if slow.is_set():
            time.sleep(4)  # stands in for the model's wait on another user's drawing
        items = items_like_a_real_drawing()
        return ReadResult(items=items, calls=[CallStats(model="fake", seconds=0.1)], seconds=0.1,
                          decisions=decide_all(items, prefixes))

    app = create_app(make_settings(tmp_path, max_upload_mb=20), reader=reader)
    server, base = run_server(app)
    png = full_size_png()
    try:
        users = [httpx.Client(base_url=base, timeout=30) for _ in range(USERS)]
        drawing_ids = []
        for user in users:
            user.post("/upload", files={"file": ("big.png", png, "image/png")})
            for _ in range(100):
                drawing = user.get("/api/drawings").json()[0]
                if drawing["state"] == "in_review":
                    break
                time.sleep(0.1)
            drawing_ids.append(drawing["id"])

        # A seventh user's drawing keeps the worker busy during the measurement (NFR-04).
        slow.set()
        busy_user = httpx.Client(base_url=base, timeout=30)
        busy_user.post("/upload", files={"file": ("other.png", png, "image/png")})

        def one_user_session(user, drawing_id):
            timings = {"open": [], "change": [], "image": [], "approve+export": []}

            def timed(kind, call):
                started = time.perf_counter()
                response = call()
                timings[kind].append(time.perf_counter() - started)
                assert response.status_code == 200, response.text
                return response

            items = timed("open", lambda: user.get(f"/api/drawings/{drawing_id}")).json()["items"]
            timed("image", lambda: user.get(f"/drawings/{drawing_id}/image"))
            for item in items:
                if item["status"] == "Review":
                    timed("change", lambda: user.patch(f"/api/items/{item['id']}", json={"status": "Include"}))
            for item in items[:10]:
                timed("change", lambda: user.patch(f"/api/items/{item['id']}", json={"tag": item["tag"] + "x"}))
                timed("open", lambda: user.get(f"/api/drawings/{drawing_id}"))

            def approve_and_export():
                user.post(f"/api/drawings/{drawing_id}/approve", json={"missed_equipment_checked": True})
                return user.post(f"/api/drawings/{drawing_id}/export")
            timed("approve+export", approve_and_export)
            return timings

        with ThreadPoolExecutor(USERS) as pool:
            results = list(pool.map(one_user_session, users, drawing_ids))
        assert busy_user.get("/api/drawings").json()[0]["state"] == "processing"  # it really overlapped
    finally:
        server.should_exit = True

    all_times = [t for result in results for times in result.values() for t in times]
    print(f"\n{len(all_times)} actions by {USERS} users: median {statistics.median(all_times):.3f} s, "
          f"p95 {p95(all_times):.3f} s, slowest {max(all_times):.3f} s")
    for kind in results[0]:
        times = [t for result in results for t in result[kind]]
        print(f"  {kind:15s} n={len(times):3d}  median {statistics.median(times):.3f} s  max {max(times):.3f} s")
    assert p95(all_times) < LIMIT_SECONDS
    assert max(t for result in results for t in result["approve+export"]) < LIMIT_SECONDS


def test_core_work_on_a_full_size_page_leaves_time_for_the_model(monkeypatch):
    # Every tile gets a reply with 5 symbols, as on a busy drawing.
    reply = {"items": [{"id": n, "class": "valve", "box": [100 + 150 * n, 100, 180 + 150 * n, 180],
                        "tag": f"GH-{n}"} for n in range(5)]}
    body = {"choices": [{"message": {"content": json.dumps(reply)}}], "usage": {"cost": 0.0}}
    monkeypatch.setattr(model_adapter.httpx, "post", lambda url, **kwargs: httpx.Response(200, json=body))

    settings = config.load_settings()
    spec = config.load_models()["gemini38_flash"]
    page = Image.new("RGB", (WIDTH, HEIGHT), "white")
    started = time.perf_counter()
    result = process_page(page, spec, settings, config.load_prompt(), "test-key", config.load_tag_prefixes())
    seconds = time.perf_counter() - started

    print(f"\ncore work on a {WIDTH}x{HEIGHT} page: {len(result.calls)} tiles, "
          f"{len(result.items)} items, {seconds:.2f} s (model time excluded)")
    assert len(result.calls) == 28 and not result.failed_calls
    assert seconds < 30  # NFR-03 allows 180 s per page in total; the model needs about 15 s
