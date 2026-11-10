"""TV1 part 5: text step on each drawing.
Usage: run_ocr.py <engine paddle_server|rapid_server|rapid_mobile> <tag> <IDs...>
 Tokens (confidential text) stay in the local data dir;
results/ gets times, counts and memory only."""
import json
import sys
import time

import fitz

from common import DATA, PeakRSS, save_result
from kks import parse
from models import load_ocr_engine
from ocr import USABLE_WORDS, ocr_tokens, text_layer_tokens
from render import render_dpi, render_gray

engine_name, tag = sys.argv[1], sys.argv[2]
IDS = sys.argv[3:]
reg = json.load(open(DATA / "registry.json"))
(DATA / "ocr").mkdir(exist_ok=True)

t0 = time.perf_counter()
ocr = load_ocr_engine(engine_name)
load_s = time.perf_counter() - t0
out = {"engine": engine_name, "model_load_s": round(load_s, 1), "drawings": {}}
with PeakRSS() as mem:
    for rid in IDS:
        page = fitz.open(reg[rid]["original"])[0]
        dpi = render_dpi(page)
        t = time.perf_counter()
        gray = render_gray(page, dpi)
        render_s = time.perf_counter() - t
        layer = text_layer_tokens(page, dpi)
        t = time.perf_counter()
        tokens, n_tiles = ocr_tokens(ocr, gray)
        ocr_s = time.perf_counter() - t
        for tok in tokens + layer:
            tok["kks"] = parse(tok["text"])
        (DATA / "ocr" / f"{engine_name}_{rid}.json").write_text(json.dumps({"render_dpi": dpi, "shape": gray.shape,
                                                               "ocr": tokens, "text_layer": layer}))
        out["drawings"][rid] = {
            "canonical_px": [gray.shape[1], gray.shape[0]], "render_dpi": dpi,
            "render_s": round(render_s, 1), "ocr_s": round(ocr_s, 1), "ocr_tiles": n_tiles,
            "ocr_s_per_tile": round(ocr_s / n_tiles, 2),
            "ocr_tokens": len(tokens), "ocr_kks_valid": sum(1 for x in tokens if x["kks"]),
            "ocr_merged_tags": sum(1 for x in tokens if x.get("merged")),
            "ocr_tokens_score_ge_0_8": sum(1 for x in tokens if x["score"] >= 0.8),
            "text_layer_words": len(layer), "text_layer_kks_valid": sum(1 for x in layer if x["kks"]),
            "text_layer_rule_usable": len(layer) >= USABLE_WORDS,
        }
        print(rid, out["drawings"][rid], flush=True)
out["peak_rss_gb"] = mem.peak_gb
save_result(f"ocr_{engine_name}_{tag}.json", out)
