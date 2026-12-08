"""Gates T and M (OQ5, OQ20): the production configuration end to end in ONE process with the
models loaded once, as the worker would run it (ADR-005): render -> RF-DETR (1280 px tiles, MPS)
-> OWLv2 -> OCR -> Stage 3. Per-step times and peak RSS.
Usage: pipeline.py <ocr engine> <tag> <IDs...>"""
import json
import sys
import time

import fitz

from common import DATA, PeakRSS, save_result
from detector import detect
from major import LOW_DPI, Owl, load_library
from models import load_ocr_engine, load_rfdetr
from ocr import ocr_tokens
from render import render_dpi, render_gray
import stage3
from kks import parse

engine_name, tag = sys.argv[1], sys.argv[2]
IDS = sys.argv[3:]
reg = json.load(open(DATA / "registry.json"))

out = {"ocr_engine": engine_name, "drawings": {}}
with PeakRSS() as mem:
    t = time.perf_counter()
    rf = load_rfdetr("mps")
    version, exemplars = load_library()
    owl = Owl(exemplars)
    ocr = load_ocr_engine(engine_name)
    out["model_load_s"] = round(time.perf_counter() - t, 1)
    out["rss_after_load_gb"] = round(mem._rss() / 2**30, 3)
    for rid in IDS:
        steps = {}
        page = fitz.open(reg[rid]["original"])[0]
        dpi = render_dpi(page)
        t = time.perf_counter()
        gray = render_gray(page, dpi)
        low = render_gray(page, LOW_DPI)
        steps["render"] = time.perf_counter() - t
        t = time.perf_counter()
        dets, _ = detect(rf, gray, 1280)
        steps["rfdetr"] = time.perf_counter() - t
        t = time.perf_counter()
        major = owl.detect(low, dpi / LOW_DPI)
        steps["owlv2"] = time.perf_counter() - t
        t = time.perf_counter()
        toks, _ = ocr_tokens(ocr, gray)
        for x in toks:
            x["kks"] = parse(x["text"])
        steps["ocr"] = time.perf_counter() - t
        (DATA / "det" / f"rfdetr_mps_1280_{rid}.json").write_text(json.dumps(dets))
        (DATA / "det" / f"owlv2_{rid}.json").write_text(json.dumps(major))
        (DATA / "ocr" / f"{engine_name}_{rid}.json").write_text(json.dumps({"render_dpi": dpi, "shape": gray.shape,
                                                                            "ocr": toks, "text_layer": []}))
        t = time.perf_counter()
        stage3.run(rid, engine_name)
        steps["stage3"] = time.perf_counter() - t
        total = sum(steps.values())
        out["drawings"][rid] = {"canonical_px": [gray.shape[1], gray.shape[0]],
                                "steps_s": {k: round(v, 1) for k, v in steps.items()},
                                "total_s": round(total, 1), "total_min": round(total / 60, 2)}
        print(rid, out["drawings"][rid], flush=True)
out["peak_rss_gb"] = mem.peak_gb
save_result(f"pipeline_{engine_name}_{tag}.json", out)
