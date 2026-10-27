"""Turn the owner's exemplar selection into the versioned exemplar library (Phase 3 Section 5.2).
Crops stay in the local data dir; the manifest (IDs, boxes, DPI, SHA-256) is versioned in Git.
Usage: build_exemplars.py <path to exemplar_selection.json>"""
import hashlib
import json
import sys

import cv2
import fitz

from common import DATA, HERE, sha256
from render import render_dpi, render_gray

LOW_DPI = 150
selection = json.load(open(sys.argv[1]))
cands = {c["id"]: c for c in json.load(open(DATA / "exemplar_review" / "candidates.json"))}
reg = json.load(open(DATA / "registry.json"))
lib = DATA / "exemplars"
lib.mkdir(exist_ok=True)

pages, entries = {}, []
for i, s in enumerate(sorted(selection, key=lambda s: (s["class"], s["id"]))):
    c = cands[s["id"]]
    rid = c["drawing"]
    if rid not in pages:
        page = fitz.open(reg[rid]["original"])[0]
        dpi = render_dpi(page)
        pages[rid] = (dpi, render_gray(page, dpi), render_gray(page, LOW_DPI))
    dpi, full, low = pages[rid]
    x0, y0 = c["crop_origin_px"]
    b = s["box_in_crop_px"]
    box = [x0 + b[0], y0 + b[1], x0 + b[2], y0 + b[3]]
    f = LOW_DPI / dpi
    name = f"{s['class']}_{i:02d}"
    cv2.imwrite(str(lib / f"{name}_full.png"), full[box[1]:box[3], box[0]:box[2]])
    lb = [int(round(v * f)) for v in box]
    cv2.imwrite(str(lib / f"{name}_150.png"), low[lb[1]:lb[3], lb[0]:lb[2]])
    entries.append({"name": name, "class": s["class"], "drawing": rid, "page": 0, "box_px": box,
                    "render_dpi": dpi, "sha256_full": sha256(lib / f"{name}_full.png"),
                    "sha256_150": sha256(lib / f"{name}_150.png")})

manifest = {"entries": entries}
body = json.dumps(entries, sort_keys=True).encode()
manifest["version"] = "exemplars_v1-" + hashlib.sha256(body).hexdigest()[:12]
(HERE / "exemplars_manifest.json").write_text(json.dumps(manifest, indent=1))
(lib / "manifest.json").write_text(json.dumps(manifest, indent=1))
from collections import Counter
print(manifest["version"], dict(Counter(e["class"] for e in entries)))
