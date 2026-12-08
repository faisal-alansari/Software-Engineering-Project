"""TV1 part 4: local VLM probe (Qwen3.5-9B through Ollama). On 960 px tiles of the 150 DPI page,
the model is asked to list major-equipment symbols with boxes as JSON. Tiles: up to 4 per drawing
that contain a mark typed as major equipment, plus 2 fixed random tiles. Measures box usefulness
(mark recall with the same matching rule), invented/invalid output, time per tile and memory.
Usage: vlm_probe.py <ocr engine> <IDs...>"""
import base64
import json
import random
import subprocess
import sys
import time

import cv2
import fitz
import numpy as np
import psutil
import requests

from common import DATA, save_result
from marks import centre_in, expand, typed_marks
from ocr import tiles
from render import render_dpi, render_gray

MODEL = "qwen3.5:9b"
LOW_DPI, TILE, STEP = 150, 960, 720
CLASSES = ["pump", "tank", "heater", "heat_exchanger", "filter", "motor"]
PROMPT = ("This image is a crop of a scanned piping and instrumentation diagram (P&ID). "
          "Find every symbol of these equipment types: pump, tank or vessel, heater, heat exchanger or "
          "cooler, filter or strainer, motor. Do not list valves, instruments, pipes or text. "
          "Return only JSON of the form {\"items\": [{\"class\": one of " + json.dumps(CLASSES) +
          ", \"box\": [x0, y0, x1, y1]}]} with box coordinates normalised to 0-1000 of this image. "
          "Return {\"items\": []} if there are none.")
SCHEMA = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {
    "class": {"type": "string", "enum": CLASSES}, "box": {"type": "array", "items": {"type": "number"},
                                                          "minItems": 4, "maxItems": 4}},
    "required": ["class", "box"]}}}, "required": ["items"]}

engine = sys.argv[1]
IDS = sys.argv[2:]
reg = json.load(open(DATA / "registry.json"))
rnd = random.Random(7)


def ollama_rss():
    total = 0
    for p in psutil.process_iter(["name", "cmdline"]):
        try:
            if "ollama" in (p.info["name"] or "").lower() or any("ollama" in c for c in (p.info["cmdline"] or [])):
                total += p.memory_info().rss
        except psutil.Error:
            pass
    return total


def ask(tile):
    ok, png = cv2.imencode(".png", tile)
    t = time.perf_counter()
    r = requests.post("http://localhost:11434/api/chat", timeout=600, json={
        "model": MODEL, "stream": False, "format": SCHEMA, "think": False,
        "options": {"temperature": 0, "num_ctx": 8192},
        "messages": [{"role": "user", "content": PROMPT, "images": [base64.b64encode(png).decode()]}]})
    secs = time.perf_counter() - t
    try:
        items = json.loads(r.json()["message"]["content"])["items"]
        valid = all(len(i["box"]) == 4 and 0 <= min(i["box"]) and max(i["box"]) <= 1000 and
                    i["box"][0] < i["box"][2] and i["box"][1] < i["box"][3] for i in items)
    except Exception:
        items, valid = [], False
    return items, valid, secs


out = {"model": MODEL, "prompt": PROMPT, "tiles": [], "drawings": {}}
subprocess.run(["ollama", "stop", MODEL], capture_output=True)
peak = 0
for rid in IDS:
    page = fitz.open(reg[rid]["original"])[0]
    dpi = render_dpi(page)
    scale = dpi / LOW_DPI
    low = render_gray(page, LOW_DPI)
    grid = tiles(*low.shape, TILE, STEP)
    marks = [m for m in typed_marks(rid, engine) if m["group"] == "major"]
    with_major = [g for g in grid if any(centre_in(m["bbox_px"], [v * scale for v in g]) for m in marks)]
    chosen = with_major[:4] + rnd.sample([g for g in grid if g not in with_major], k=min(2, len(grid) - len(with_major)))
    dets, n_valid, secs_all = [], 0, []
    for g in chosen:
        x0, y0, x1, y1 = g
        tile = np.full((TILE, TILE), 255, np.uint8)
        tile[:y1 - y0, :x1 - x0] = low[y0:y1, x0:x1]
        items, valid, secs = ask(tile)
        peak = max(peak, ollama_rss())
        n_valid += valid
        secs_all.append(secs)
        for i in items if valid else []:
            b = i["box"]
            dets.append({"source": "vlm", "project_type": i["class"], "tile": list(g),
                         "bbox_px": [(x0 + b[0] * TILE / 1000) * scale, (y0 + b[1] * TILE / 1000) * scale,
                                     (x0 + b[2] * TILE / 1000) * scale, (y0 + b[3] * TILE / 1000) * scale]})
    (DATA / "det" / f"vlm_{rid}.json").write_text(json.dumps({"tiles": [list(g) for g in chosen], "scale": scale,
                                                              "detections": dets}))
    in_tiles = [m for m in marks if any(centre_in(m["bbox_px"], [v * scale for v in g]) for g in chosen)]
    hit = sum(any(centre_in(d["bbox_px"], expand(m["bbox_px"], 0.5)) for d in dets) for m in in_tiles)
    out["drawings"][rid] = {"tiles": len(chosen), "tiles_with_major_marks": len(with_major[:4]),
                            "valid_json_tiles": n_valid, "items_returned": len(dets),
                            "major_marks_in_tiles": len(in_tiles), "major_marks_hit": hit,
                            "s_per_tile_mean": round(float(np.mean(secs_all)), 1),
                            "s_per_tile_max": round(float(np.max(secs_all)), 1)}
    print(rid, out["drawings"][rid], flush=True)
out["first_call_includes_model_load"] = True
out["peak_ollama_rss_gb"] = round(peak / 2**30, 2)
del out["tiles"]
save_result("vlm_probe.json", out)
