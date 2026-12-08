"""OQ16 / gate C (run 2: non-overlapping markers, sub-pixel centres; run 1 kept as
results/oq16_coordinates_run1_overlapping_markers.json): canonical pixel -> PDF point -> drawn on the PDF page -> re-rendered -> pixel.
Uses the export conversion of ADR-010: point = pixel x 72 / DPI, then the page derotation matrix.
Tested on the original pages (G1 is a real 90-degree page) and on copies of S2 rotated
90/180/270 degrees. Max centre error must be <= 1 canonical pixel."""
import json

import cv2
import fitz
import numpy as np

from common import DATA, save_result
from render import render_dpi

reg = json.load(open(DATA / "registry.json"))
rng = np.random.default_rng(42)
N, SIDE = 60, 12   # markers per page, marker side in canonical px


def roundtrip(doc, label):
    page = doc[0]
    dpi = render_dpi(page)
    W, H = int(page.rect.width * dpi / 72), int(page.rect.height * dpi / 72)
    centres = []
    while len(centres) < N:            # markers kept >= 5 sides apart so blobs never merge
        c = np.array([rng.uniform(100, W - 100), rng.uniform(100, H - 100)])
        if all(np.linalg.norm(c - o) > 5 * SIDE for o in centres):
            centres.append(c)
    centres = np.array(centres)
    s = 72 / dpi
    for cx, cy in centres:
        r = fitz.Rect((cx - SIDE / 2) * s, (cy - SIDE / 2) * s, (cx + SIDE / 2) * s, (cy + SIDE / 2) * s)
        page.draw_rect(r * page.derotation_matrix, color=None, fill=(1, 0, 0), width=0)
    pix = page.get_pixmap(dpi=dpi)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)
    redness = np.clip(img[:, :, 0].astype(float) - img[:, :, 1].astype(float), 0, None)   # 0 on gray scans
    red = (redness > 60).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(red, np.ones((3, 3), np.uint8)))
    found = []
    for k in range(1, n):              # sub-pixel centre weighted by redness (handles anti-aliasing)
        if stats[k, cv2.CC_STAT_AREA] < SIDE * SIDE * 0.5:
            continue
        ys, xs = np.nonzero(lab == k)
        wgt = redness[ys, xs]
        found.append([np.sum(xs * wgt) / wgt.sum() + 0.5, np.sum(ys * wgt) / wgt.sum() + 0.5])
    found = np.array(found)
    errs = [float(np.min(np.linalg.norm(found - c, axis=1))) for c in centres] if len(found) else [float("inf")]
    return {"page_rotation": page.rotation, "render_dpi": dpi, "canonical_px": [pix.w, pix.h],
            "markers": N, "markers_found": int(len(found)),
            "max_error_px": round(max(errs), 3), "mean_error_px": round(float(np.mean(errs)), 3)}


out = {}
for rid in ["G1", "G2", "S2", "S5", "S8"]:
    out[rid] = roundtrip(fitz.open(reg[rid]["original"]), rid)
for rot in (90, 180, 270):
    doc = fitz.open(reg["S2"]["original"])
    doc[0].set_rotation(rot)
    out[f"S2_rotated_{rot}"] = roundtrip(doc, rot)
out["max_error_px_all"] = max(v["max_error_px"] for v in out.values() if isinstance(v, dict))
out["gate_C_pass"] = out["max_error_px_all"] <= 1.0
save_result("oq16_coordinates.json", out)
print(json.dumps(out, indent=1))
