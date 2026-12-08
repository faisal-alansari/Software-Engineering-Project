"""TV1 part 6: Stage 3 geometric line tracing (Phase 3 Section 6.1) for detected manual valves.
1. binarise (Otsu), remove specks; 2. mask every detected symbol and text box; 3. skeletonise;
4. snap the valve to skeleton pixels at its box edges (0.5 x symbol diagonal); 5. trace each side,
passing through other valves/fittings, until an instrument, equipment, open end, dashed line,
thick (main) line or the length limit; 6. classify: R06 Exclude / R07 Exclude / R04 Include / Review.
Usage: stage3.py <ocr engine> <IDs...>"""
import json
import sys
import time
from collections import Counter, deque

import cv2
import fitz
import numpy as np
from skimage.morphology import skeletonize

from common import DATA, PeakRSS, save_result
from render import render_dpi, render_gray

ACCEPT = 0.60
MAX_TRACE = 4000          # px at 300 DPI (about 34 cm)
SHORT_END = 4.0           # open end within 4 x symbol diagonal counts as a drain/vent end (R07)
DASH_GAP = 30             # px: a gap this small with a collinear continuation = dashed line
MAIN_WIDTH_RATIO = 1.5    # stroke width >= 1.5 x page median = main process line
PASS_THROUGH = {"manual_valve", "actuated_valve", "check_valve", "pipe_fitting"}
INSTRUMENT = {"field_instrument", "panel_instrument"}
EQUIPMENT = {"pump", "tank", "heater", "heat_exchanger", "filter", "motor", "relief_device", "terminal_box"}
NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

reg = json.load(open(DATA / "registry.json"))


def load_items(rid):
    # RF-DETR items only: the OWLv2 and template-matching outputs were not usable in TV1
    # (tens of thousands / hundreds of boxes per page), so they would mask most of the lines.
    return [d for d in json.load(open(DATA / "det" / f"rfdetr_mps_1280_{rid}.json")) if d["score"] >= 0.30]


def classify(sides, diag):
    ends = [s["end_type"] for s in sides]
    if len(sides) < 2:
        return "Review", None, "fewer than two connected sides"
    if all(e in ("instrument", "dashed_line") for e in ends):
        return "Exclude", "R06", "both sides lead to an instrument or signal line"
    short_open = [s for s in sides if s["end_type"] == "open_end" and s["length_px"] <= SHORT_END * diag]
    joins = [s for s in sides if s["end_type"] in ("junction", "main_line", "equipment")]
    if short_open and joins:
        return "Exclude", "R07", "one side is a short open end (drain/vent), the other joins a line"
    if sum(s["end_type"] in ("equipment", "main_line") for s in sides) >= 2:
        return "Include", "R04", "on a continuous line between equipment or main lines"
    return "Review", None, "context not conclusive"


def run(rid, engine):
    page = fitz.open(reg[rid]["original"])[0]
    gray = render_gray(page, render_dpi(page))
    h, w = gray.shape
    _, binv = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(binv, connectivity=8)
    binv[np.isin(lab, np.where(stats[:, cv2.CC_STAT_AREA] < 30)[0])] = 0
    dist = cv2.distanceTransform(binv, cv2.DIST_L2, 3)
    items = load_items(rid)
    toks = json.load(open(DATA / "ocr" / f"{engine}_{rid}.json"))["ocr"]
    owner = np.full((h, w), -1, np.int32)        # which item box covers a pixel
    lines = binv.copy()
    for t in toks:
        x0, y0, x1, y1 = map(int, t["bbox_px"])
        lines[max(0, y0):y1, max(0, x0):x1] = 0
    for k, it in enumerate(items):
        x0, y0, x1, y1 = map(int, it["bbox_px"])
        lines[max(0, y0):y1, max(0, x0):x1] = 0
        owner[max(0, y0):y1, max(0, x0):x1] = k
    skel = skeletonize(lines > 0)
    ys, xs = np.nonzero(skel)
    widths = 2 * dist[ys, xs]
    median_w = float(np.median(widths)) if len(widths) else 1.0

    def seeds_for(box, diag):
        snap = int(0.5 * diag)
        x0, y0, x1, y1 = map(int, box)
        X0, Y0, X1, Y1 = max(0, x0 - snap), max(0, y0 - snap), min(w, x1 + snap), min(h, y1 + snap)
        sub = skel[Y0:Y1, X0:X1].copy()
        sub[max(0, y0 - Y0):y1 - Y0, max(0, x0 - X0):x1 - X0] = False   # outside the box only
        pts = np.argwhere(sub)
        if len(pts) == 0:
            return []
        # group seed pixels into sides by connectivity
        m = np.zeros_like(sub, np.uint8)
        m[pts[:, 0], pts[:, 1]] = 1
        nc, lb = cv2.connectedComponents(m, connectivity=8)
        sides = []
        for c in range(1, nc):
            p = np.argwhere(lb == c)
            # take the seed pixel closest to the box
            d = np.abs(p[:, 1] + X0 - (x0 + x1) / 2) + np.abs(p[:, 0] + Y0 - (y0 + y1) / 2)
            yy, xx = p[np.argmin(d)]
            sides.append((int(yy + Y0), int(xx + X0)))
        return sides

    def dashed_continuation(y, x, py, px):
        dy, dx = y - py, x - px
        norm = max(1e-6, (dy * dy + dx * dx) ** 0.5)
        for step in range(3, DASH_GAP):
            yy, xx = int(round(y + dy / norm * step)), int(round(x + dx / norm * step))
            if 0 <= yy < h and 0 <= xx < w and skel[max(0, yy - 1):yy + 2, max(0, xx - 1):xx + 2].any():
                return True
        return False

    def trace(seed, start_item, diag):
        seen = {seed}
        q = deque([(seed, seed, 0)])
        thick = 0
        frontier_end = None
        while q:
            (y, x), prev, length = q.popleft()
            if length > MAX_TRACE:
                return {"end_type": "unknown", "length_px": length}
            if 2 * dist[y, x] >= MAIN_WIDTH_RATIO * median_w and length > diag:
                thick += 1
                if thick > 20:
                    return {"end_type": "main_line", "length_px": length}
            nbrs = [(y + dy, x + dx) for dy, dx in NB if 0 <= y + dy < h and 0 <= x + dx < w
                    and skel[y + dy, x + dx] and (y + dy, x + dx) not in seen]
            if not nbrs:
                # symbol boxes are masked out, so a line ends at the edge of the box it enters
                near = {owner[yy, xx] for yy in range(max(0, y - 6), min(h, y + 7))
                        for xx in range(max(0, x - 6), min(w, x + 7))} - {-1, start_item}
                kinds = {items[kk]["project_type"] for kk in near}
                if kinds & INSTRUMENT:
                    return {"end_type": "instrument", "length_px": length}
                if kinds & EQUIPMENT:
                    return {"end_type": "equipment", "length_px": length}
                # pass through a valve/fitting box: continue from its other sides
                jumped = False
                for kk in near:
                    if items[kk]["project_type"] in PASS_THROUGH:
                        b = items[kk]["bbox_px"]
                        for s in seeds_for(b, ((b[2] - b[0]) ** 2 + (b[3] - b[1]) ** 2) ** 0.5):
                            if s not in seen:
                                seen.add(s)
                                q.append((s, s, length + 1))
                                jumped = True
                if not jumped and not q:
                    frontier_end = {"end_type": "dashed_line" if dashed_continuation(y, x, *prev) else "open_end",
                                    "length_px": length}
                continue
            if len(nbrs) >= 2 and length > 2:
                return {"end_type": "junction", "length_px": length}
            for nb in nbrs:
                seen.add(nb)
                q.append((nb, (y, x), length + 1))
        return frontier_end or {"end_type": "unknown", "length_px": 0}

    decisions = []
    for k, it in enumerate(items):
        if it.get("project_type") != "manual_valve" or it["score"] < ACCEPT:
            continue
        b = it["bbox_px"]
        diag = ((b[2] - b[0]) ** 2 + (b[3] - b[1]) ** 2) ** 0.5
        seeds = seeds_for(b, diag)
        if not seeds:
            decisions.append({"item": k, "bbox_px": b, "status": "Review", "rule": None,
                              "reason": "not connected to a traced line", "sides": []})
            continue
        sides = [trace(s, k, diag) for s in seeds[:4]]
        status, rule, reason = classify(sides, diag)
        decisions.append({"item": k, "bbox_px": b, "status": status, "rule": rule, "reason": reason,
                          "sides": [{"end_type": s["end_type"], "length_px": s["length_px"]} for s in sides]})
    return decisions, median_w


def main(engine, ids):
    out = {"ocr_engine": engine, "drawings": {}}
    for rid in ids:
        with PeakRSS() as mem:
            t = time.perf_counter()
            dec, mw = run(rid, engine)
            secs = time.perf_counter() - t
        (DATA / "det" / f"stage3_{rid}.json").write_text(json.dumps(dec))
        out["drawings"][rid] = {"seconds": round(secs, 1), "peak_rss_gb": mem.peak_gb, "manual_valves": len(dec),
                                "median_line_width_px": round(mw, 2),
                                "decisions": dict(Counter(f"{d['status']}:{d['rule']}" for d in dec)),
                                "end_types": dict(Counter(s["end_type"] for d in dec for s in d["sides"]))}
        print(rid, out["drawings"][rid], flush=True)
    save_result("stage3.json", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
