"""Starts PostgreSQL-backed API and worker processes for the TV2 scenarios and collects metrics."""
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import fitz
import httpx
import psycopg
import pytest

from tv2app.config import CONNINFO
from tv2app.db import create_all

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS_FILE = os.environ.get("TV2_RESULTS_FILE", "tv2_scenarios.json")
PORT = 8765
BASE = f"http://127.0.0.1:{PORT}"
ENV = {**os.environ, "PYTHONPATH": str(ROOT), "TV2_TEST_MODE": "1", "TV2_TIME_LIMIT_S": "10",
       "TV2_STALL_HEARTBEAT_S": "30"}
METRICS = {}


def sql(query, *args):
    with psycopg.connect(CONNINFO, autocommit=True) as c:
        cur = c.execute(query, args)
        return cur.fetchall() if cur.description else None


def make_pdf(pages=1, size=(1191, 842)):
    doc = fitz.open()
    for i in range(pages):
        p = doc.new_page(width=size[0], height=size[1])
        p.insert_text((72, 72), f"synthetic test page {i + 1}", fontsize=24)
        p.draw_circle((400, 400), 30)
    return doc.tobytes()


class Worker:
    def __init__(self):
        self.proc = None

    def start(self):
        self.proc = subprocess.Popen([sys.executable, "-m", "tv2app.worker"], cwd=ROOT, env=ENV)
        deadline = time.time() + 30
        while time.time() < deadline:
            if sql("select count(*) from procrastinate_workers where last_heartbeat > now() - interval '5 seconds'")[0][0]:
                return
            time.sleep(0.5)
        raise RuntimeError("worker did not start")

    def kill9(self):
        self.proc.send_signal(signal.SIGKILL)
        self.proc.wait()

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(15)
            except subprocess.TimeoutExpired:
                self.proc.kill()


@pytest.fixture(scope="session", autouse=True)
def stack():
    create_all()    # on a fresh database the application tables must exist before they are emptied
    sql("truncate change_log, item, drawing, user_session cascade")
    sql("delete from procrastinate_jobs")
    sql("delete from procrastinate_workers")
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "tv2app.api:api", "--port", str(PORT),
                            "--log-level", "warning"], cwd=ROOT, env=ENV)
    for _ in range(60):
        try:
            if httpx.get(f"{BASE}/api/health").status_code == 200:
                break
        except httpx.HTTPError:
            time.sleep(0.5)
    worker = Worker()
    worker.start()
    yield worker
    worker.stop()
    api.terminate()
    api.wait()
    (RESULTS / RESULTS_FILE).write_text(json.dumps(METRICS, indent=2, sort_keys=True))


@pytest.fixture
def worker(stack):
    if stack.proc.poll() is not None:
        stack.start()
    return stack


@pytest.fixture
def client():
    with httpx.Client(base_url=BASE, timeout=30) as c:
        yield c


def wait_status(client, drawing_id, wanted, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = client.get(f"/api/drawings/{drawing_id}").json()
        if st["status"] in wanted:
            return st, time.time() - t0
        time.sleep(0.25)
    raise AssertionError(f"status not in {wanted} after {timeout}s: {st}")
