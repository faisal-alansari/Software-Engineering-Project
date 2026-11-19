"""Performance at real drawing size (NFR-01 to NFR-04).

- NFR-01/02/04: 6 users review and export full-size drawings (A1 at 300 DPI,
  9934 x 7016 px, 120 tags) on a real running server while another drawing
  is being processed. 95% of actions must answer within 3 s, exports included.
- NFR-03: the whole core (rescale, tiles, the real YOLO model, merging) on a
  full-size page must stay far below 3 minutes. Skipped if the model file
  is missing.

Run with `-s` to see the measured times.
"""

import io
import socket
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import pytest
import uvicorn
from PIL import Image

from pid_scope import config
from pid_scope.core.models import Box, Item, ReadResult
from pid_scope.core.pipeline import process_page
from pid_scope.web.app import create_app
from tests.web.conftest import make_settings

WIDTH, HEIGHT = 9934, 7016        # an A1 drawing at 300 DPI
USERS = 6                         # NFR-01
LIMIT_SECONDS = 3.0               # NFR-02


def full_size_png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (WIDTH, HEIGHT), "white").save(buffer, format="PNG")
    return buffer.getvalue()


def items_like_a_real_drawing(count=120) -> list[Item]:
    items = []
    for n in range(count):
        x, y = 200 + (n % 15) * 450, 200 + (n // 15) * 500
        items.append(Item(n + 1, "Control Valve", Box(x, y, x + 120, y + 60), confidence=0.9))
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
    slow, measured = threading.Event(), threading.Event()

    def reader(page):
        if slow.is_set():
            measured.wait(60)  # stands in for the detector working on another user's drawing
        return ReadResult(items=items_like_a_real_drawing(), seconds=0.1)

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
            for item in items[:10]:
                url, tag = f"/api/items/{item['id']}", f"11MBA10 AA{item['number']:03}"
                timed("change", lambda url=url: user.patch(url, json={"status": "Exclude"}))
                timed("change", lambda url=url, tag=tag: user.patch(url, json={"tag": tag}))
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
        measured.set()
        server.should_exit = True

    all_times = [t for result in results for times in result.values() for t in times]
    print(f"\n{len(all_times)} actions by {USERS} users: median {statistics.median(all_times):.3f} s, "
          f"p95 {p95(all_times):.3f} s, slowest {max(all_times):.3f} s")
    for kind in results[0]:
        times = [t for result in results for t in result[kind]]
        print(f"  {kind:15s} n={len(times):3d}  median {statistics.median(times):.3f} s  max {max(times):.3f} s")
    assert p95(all_times) < LIMIT_SECONDS
    assert max(t for result in results for t in result["approve+export"]) < LIMIT_SECONDS


SETTINGS = config.load_settings()


@pytest.mark.skipif(not Path(SETTINGS.weights).is_file(), reason="needs the model file (not in git)")
def test_whole_core_on_a_full_size_page_is_far_below_three_minutes():
    page = Image.new("RGB", (WIDTH, HEIGHT), "white")
    process_page(Image.new("RGB", (1200, 1200), "white"), SETTINGS)  # load the model once, as the website does
    started = time.perf_counter()
    result = process_page(page, SETTINGS)
    seconds = time.perf_counter() - started
    print(f"\nwhole core on a {WIDTH}x{HEIGHT} page: {len(result.items)} tags, {seconds:.2f} s")
    assert seconds < 30  # NFR-03 allows 180 s per page
