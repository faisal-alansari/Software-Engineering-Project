"""Extract the marks (PDF annotation objects) of each annotated copy and map them to the
original's canonical pixels. ST annotated copies are vector redraws with a different page
frame, so the annotated page is aligned to the original by feature matching (ORB + RANSAC).
Mark boxes stay local; results/ gets counts and alignment quality only."""
import json
import sys

import cv2
import fitz
import numpy as np

from common import DATA, save_result
from render import render_dpi, render_gray

ALIGN_DPI = 40
IDS = sys.argv[1:] or ["G1", "G2", "S2", "S5", "S8"]
reg = json.load(open(DATA / "registry.json"))
(DATA / "marks").mkdir(exist_ok=True)


def align(src, dst):
    """Similarity transform src(px) -> dst(px), trying the 4 right-angle rotations of src."""
    orb = cv2.ORB_create(20000)
    kd, dd = orb.detectAndCompute(dst, None)
    best = None
    for k in range(4):
        rot = np.ascontiguousarray(np.rot90(src, k))
        ks, ds = orb.detectAndCompute(rot, None)
        if ds is None or dd is None:
            continue
        matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(ds, dd)
        if len(matches) < 10:
            continue
        p_src = np.float32([ks[m.queryIdx].pt for m in matches])
        p_dst = np.float32([kd[m.trainIdx].pt for m in matches])
        M, inl = cv2.estimateAffinePartial2D(p_src, p_dst, method=cv2.RANSAC, ransacReprojThreshold=3)
        if M is None:
            continue
        n = int(inl.sum())
        if best is None or n > best["inliers"]:
            # compose: src px -> rotated src px -> dst px
            h, w = src.shape
            R = {0: np.array([[1, 0, 0], [0, 1, 0]]), 1: np.array([[0, 1, 0], [-1, 0, w - 1]]),
                 2: np.array([[-1, 0, w - 1], [0, -1, h - 1]]), 3: np.array([[0, -1, h - 1], [1, 0, 0]])}[k]
            R3 = np.vstack([R, [0, 0, 1]]).astype(float)
            M3 = np.vstack([M, [0, 0, 1]])
            best = {"k": k, "inliers": n, "matches": len(matches), "M": M3 @ R3}
    # correlation check after warping
    warped = cv2.warpAffine(src, best["M"][:2], (dst.shape[1], dst.shape[0]), borderValue=255)
    best["ncc"] = float(cv2.matchTemplate(warped, dst, cv2.TM_CCOEFF_NORMED)[0, 0])
    return best


summary = {}
for rid in IDS:
    orig = fitz.open(reg[rid]["original"])[0]
    ann = fitz.open(reg[rid]["annotated"])[0]
    dpi = render_dpi(orig)
    a = align(render_gray(ann, ALIGN_DPI, annots=False), render_gray(orig, ALIGN_DPI))
    s = dpi / ALIGN_DPI
    marks = []
    for annot in ann.annots():
        r = annot.rect * ann.rotation_matrix          # unrotated -> visible frame (points)
        pts = np.array([[r.x0, r.y0, 1], [r.x1, r.y0, 1], [r.x0, r.y1, 1], [r.x1, r.y1, 1]], float)
        pts[:, :2] *= ALIGN_DPI / 72                    # -> annotated px at ALIGN_DPI
        q = (a["M"] @ pts.T).T[:, :2] * s               # -> original canonical px
        marks.append({"kind": annot.type[1], "bbox_px": [float(q[:, 0].min()), float(q[:, 1].min()),
                                                         float(q[:, 0].max()), float(q[:, 1].max())]})
    w, h = orig.rect.width * dpi / 72, orig.rect.height * dpi / 72
    inside = sum(0 <= (m["bbox_px"][0] + m["bbox_px"][2]) / 2 <= w and 0 <= (m["bbox_px"][1] + m["bbox_px"][3]) / 2 <= h
                 for m in marks)
    (DATA / "marks" / f"{rid}.json").write_text(json.dumps({"render_dpi": dpi, "marks": marks}))
    scale = float(np.sqrt(abs(np.linalg.det(a["M"][:2, :2]))))
    summary[rid] = {"render_dpi": dpi, "marks": len(marks), "marks_inside_page": inside,
                    "align_rotation_deg": 90 * a["k"], "align_scale": round(scale, 4),
                    "align_inliers": a["inliers"], "align_matches": a["matches"], "align_ncc": round(a["ncc"], 3)}
    print(rid, summary[rid])
save_result("marks_summary.json", summary)
