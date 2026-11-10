"""TV1 parts 2-3: major-equipment detection with the exemplar library on the 150 DPI page.
  owlv2:    OWLv2 one-shot image-guided detection; each exemplar is embedded once and scored
            against every 960 px tile in one pass (same computation as image_guided_detection).
  template: OpenCV multi-scale (0.8-1.25) normalised cross-correlation, 4 rotations.
Usage: detect_major.py <owlv2|template> <IDs...>"""
import json
import sys
import time
from collections import Counter

import fitz

from common import DATA, PeakRSS, save_result
from major import LOW_DPI, Owl, Template, load_library
from render import render_dpi, render_gray


method = sys.argv[1]
IDS = sys.argv[2:]
reg = json.load(open(DATA / "registry.json"))
version, exemplars = load_library()
(DATA / "det").mkdir(exist_ok=True)

t0 = time.perf_counter()
det = Owl(exemplars) if method == "owlv2" else Template(exemplars)
out = {"method": method, "exemplar_library": version, "exemplars": len(exemplars),
       "setup_s": round(time.perf_counter() - t0, 1), "drawings": {}}
if method == "owlv2":
    out["self_match_scores"] = [round(s, 3) for s in det.self_score]
    out["thresholds"] = [round(float(x), 3) for x in det.thr]
with PeakRSS() as mem:
    for rid in IDS:
        page = fitz.open(reg[rid]["original"])[0]
        dpi = render_dpi(page)
        t = time.perf_counter()
        low = render_gray(page, LOW_DPI)
        dets = det.detect(low, dpi / LOW_DPI)
        secs = time.perf_counter() - t
        (DATA / "det" / f"{method}_{rid}.json").write_text(json.dumps(dets))
        out["drawings"][rid] = {"seconds": round(secs, 1), "detections": len(dets),
                                "by_class": dict(Counter(d["project_type"] for d in dets))}
        print(rid, out["drawings"][rid], flush=True)
out["peak_rss_gb"] = mem.peak_gb
save_result(f"major_{method}.json", out)
