"""TV1 part 1: dimtri009 RF-DETR on overlapping tiles of the canonical image.
Usage: detect_rfdetr.py <device mps|cpu> <tile 640|1280> <IDs...>"""
import json
import sys
import time
from collections import Counter

import fitz

from common import DATA, PeakRSS, save_result
from detector import ACCEPT, KEEP, OVERLAP, detect
from models import load_rfdetr
from render import render_dpi, render_gray

device, tile = sys.argv[1], int(sys.argv[2])
IDS = sys.argv[3:]
reg = json.load(open(DATA / "registry.json"))
(DATA / "det").mkdir(exist_ok=True)

t0 = time.perf_counter()
model = load_rfdetr(device)
out = {"device": device, "tile": tile, "overlap": OVERLAP, "keep": KEEP, "accept": ACCEPT,
       "model_load_s": round(time.perf_counter() - t0, 1), "drawings": {}}
with PeakRSS() as mem:
    for rid in IDS:
        page = fitz.open(reg[rid]["original"])[0]
        gray = render_gray(page, render_dpi(page))
        t = time.perf_counter()
        dets, n_tiles = detect(model, gray, tile)
        secs = time.perf_counter() - t
        (DATA / "det" / f"rfdetr_{device}_{tile}_{rid}.json").write_text(json.dumps(dets))
        out["drawings"][rid] = {
            "seconds": round(secs, 1), "tiles": n_tiles, "s_per_tile": round(secs / n_tiles, 3),
            "detections": len(dets), "accepted_ge_0_6": sum(d["score"] >= ACCEPT for d in dets),
            "by_project_type": dict(Counter(d["project_type"] for d in dets)),
            "by_raw_class": dict(Counter(d["raw_class"] for d in dets)),
        }
        print(rid, {k: v for k, v in out["drawings"][rid].items() if k != "by_raw_class"}, flush=True)
out["peak_rss_gb"] = mem.peak_gb
save_result(f"rfdetr_{device}_{tile}.json", out)
