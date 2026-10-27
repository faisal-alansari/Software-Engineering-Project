"""OQ12 / gate B: browser memory and pan/zoom frame rate for one full-resolution page image in a
react-konva canvas. Synthetic PNGs with the real canonical pixel sizes are used, because decoded
image memory depends on the pixel size, not the drawing content (no company data involved)."""
import json
import subprocess
import threading
import time
from pathlib import Path

import fitz
import numpy as np
import psutil
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
APP = HERE / "browser_test"
PUBLIC = APP / "public" / "synthetic"
SIZES = {  # canonical pixels at 300 DPI (TV1 inventory) and the Phase 2 overview level
    "overview_4096": (4096, 2894),
    "A3_300dpi": (4963, 3509),
    "A1_300dpi": (9933, 7017),
    "A1_extended_300dpi": (14046, 7017),
}


def synthetic_png(path, w, h):
    rng = np.random.default_rng(0)
    img = np.full((h, w), 255, np.uint8)
    for _ in range(400):                       # line-drawing-like content
        if rng.random() < 0.5:
            y = rng.integers(0, h); x0, x1 = sorted(rng.integers(0, w, 2)); img[y:y + 3, x0:x1] = 0
        else:
            x = rng.integers(0, w); y0, y1 = sorted(rng.integers(0, h, 2)); img[y0:y1, x:x + 3] = 0
    fitz.Pixmap(fitz.csGRAY, w, h, img.tobytes(), False).save(path)


class ChromeMemory(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.peak = {"renderer": 0, "gpu": 0, "total": 0}
        self.stop = threading.Event()

    def run(self):
        me = psutil.Process()
        while not self.stop.is_set():
            per = {"renderer": 0, "gpu": 0, "total": 0}
            for p in me.children(recursive=True):
                try:
                    cmd = " ".join(p.cmdline())
                    if "Chrome" not in cmd:
                        continue
                    rss = p.memory_info().rss
                except psutil.Error:
                    continue
                per["total"] += rss
                if "--type=renderer" in cmd:
                    per["renderer"] = max(per["renderer"], rss)
                elif "--type=gpu-process" in cmd:
                    per["gpu"] = max(per["gpu"], rss)
            for k in per:
                self.peak[k] = max(self.peak[k], per[k])
            time.sleep(0.1)


def main():
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for name, (w, h) in SIZES.items():
        if not (PUBLIC / f"{name}.png").exists():
            synthetic_png(str(PUBLIC / f"{name}.png"), w, h)
    subprocess.run(["npm", "run", "build"], cwd=APP, check=True, capture_output=True)
    server = subprocess.Popen(["npm", "run", "preview"], cwd=APP, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)
    results = {"viewport": [1600, 1000], "browser": None, "images": {}}
    try:
        with sync_playwright() as pw:
            for name, (w, h) in SIZES.items():
                mem = ChromeMemory()
                mem.start()
                browser = pw.chromium.launch(channel="chrome", headless=False)
                results["browser"] = browser.version
                page = browser.new_page(viewport={"width": 1600, "height": 1000})
                t0 = time.time()
                page.goto(f"http://localhost:4173/?img=/synthetic/{name}.png")
                page.wait_for_function("window.__bench !== undefined", timeout=120000)
                bench = page.evaluate("window.__bench")
                time.sleep(1)
                mem.stop.set(); mem.join()
                browser.close()
                results["images"][name] = {
                    "pixels": [w, h], "megapixels": round(w * h / 1e6, 1),
                    "png_bytes": (PUBLIC / f"{name}.png").stat().st_size, **bench,
                    "wall_s": round(time.time() - t0, 1),
                    "peak_renderer_rss_gb": round(mem.peak["renderer"] / 2**30, 3),
                    "peak_gpu_rss_gb": round(mem.peak["gpu"] / 2**30, 3),
                    "peak_chrome_total_rss_gb": round(mem.peak["total"] / 2**30, 3),
                }
                print(name, results["images"][name], flush=True)
    finally:
        server.terminate()
    (HERE / "results" / "oq12_browser.json").write_text(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
