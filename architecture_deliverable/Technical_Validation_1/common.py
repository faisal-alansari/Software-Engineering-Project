"""Shared paths and helpers for Technical Validation 1.

Confidentiality rule: nothing written to RESULTS may contain drawing images,
file names or tag text. Only drawing IDs (G1, S2, ...) and numbers.
"""
import hashlib
import json
import os
import threading
import time
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
DATA = Path(os.environ.get("PID_TV_DATA", Path.home() / "pid_tv_data"))
MODELS = DATA / "models"
DRAWINGS_ROOT = Path(os.environ.get(
    "PID_DRAWINGS", Path.home() / "Downloads/drive-download-20261026T115218Z-1-001"))

RESULTS.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)
MODELS.mkdir(exist_ok=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def save_result(name: str, data) -> Path:
    path = RESULTS / name
    path.write_text(json.dumps(data, indent=2, sort_keys=True))
    return path


class PeakRSS:
    """Samples the resident memory of this process (and children) every 50 ms."""

    def __init__(self, interval=0.05):
        self.interval = interval
        self.peak = 0
        self._stop = threading.Event()
        self._proc = psutil.Process()

    def _rss(self):
        total = self._proc.memory_info().rss
        for child in self._proc.children(recursive=True):
            try:
                total += child.memory_info().rss
            except psutil.Error:
                pass
        return total

    def _run(self):
        while not self._stop.is_set():
            self.peak = max(self.peak, self._rss())
            time.sleep(self.interval)

    def __enter__(self):
        self.peak = self._rss()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._thread.join()
        self.peak = max(self.peak, self._rss())

    @property
    def peak_gb(self):
        return round(self.peak / 2**30, 3)
