"""Text step (ADR-019): PDF text layer when usable, else PP-OCRv5 on 1280 px tiles with 50%
overlap, 0 deg and 90 deg passes, de-duplication and merging of split tags.

Engines: PaddleOCR (PaddlePaddle) or RapidOCR (ONNX Runtime) with the same PP-OCRv5 models.
Split tags are merged inside each pass, in reading orientation: pieces on one line, and the
two-line ST form where the system part (e.g. 3 letters + 2 digits) sits above the unit part
(2 letters + 3 digits). The two-line form was found on rule-development drawing S2 (Phase 4)."""
import re

import numpy as np

from kks import DIGIT_FIX, parse

TILE, STEP = 1280, 640
USABLE_WORDS = 20
SYSTEM_PART = re.compile(r"^[0-9OIDQLSBZG]{0,2}[A-Z0-9]{3}[0-9OIDQLSBZG]{2}$")
UNIT_PART = re.compile(r"^[A-Z0-9]{2}[0-9OIDQLSBZG]{3}(-?[A-Z0-9]{3,4})?$")


def tiles(h, w, tile=TILE, step=STEP):
    ys = list(range(0, max(h - tile, 0) + 1, step)) or [0]
    xs = list(range(0, max(w - tile, 0) + 1, step)) or [0]
    if ys[-1] + tile < h:
        ys.append(h - tile)
    if xs[-1] + tile < w:
        xs.append(w - tile)
    return [(x, y, min(x + tile, w), min(y + tile, h)) for y in ys for x in xs]


class PaddleEngine:
    def __init__(self, ocr):
        self.ocr = ocr

    def __call__(self, crops):
        out = []
        for res in self.ocr.predict(crops):
            out.append(list(zip(res["rec_texts"], res["rec_scores"], res["rec_polys"])))
        return out


class RapidEngine:
    def __init__(self, ocr):
        self.ocr = ocr

    def __call__(self, crops):
        out = []
        for c in crops:
            r = self.ocr(c)
            out.append(list(zip(r.txts or [], r.scores or [], r.boxes if r.boxes is not None else [])))
        return out


def _box(t):
    return t["bbox"]


def _iou_contain(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    if inter == 0:
        return 0.0, 0.0
    aa = (a[2] - a[0]) * (a[3] - a[1])
    ab = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (aa + ab - inter), inter / max(1e-6, min(aa, ab))


def _dedupe(tokens):
    tokens = sorted(tokens, key=lambda t: (-len(t["text"]), -t["score"]))
    kept = []
    for t in tokens:
        if all(max(_iou_contain(_box(t), _box(k))) < 0.5 for k in kept):
            kept.append(t)
    return kept


def _clean(text):
    return re.sub(r"[\s.]", "", text.upper())


def _union(a, b, text):
    box = [min(a["bbox"][0], b["bbox"][0]), min(a["bbox"][1], b["bbox"][1]),
           max(a["bbox"][2], b["bbox"][2]), max(a["bbox"][3], b["bbox"][3])]
    return {**a, "text": text, "bbox": box, "score": min(a["score"], b["score"]), "merged": True}


def _merge_split(tokens):
    """Merge in reading orientation: same line (left-right) and two stacked lines (top-bottom)."""
    used, out = set(), []
    for i, a in enumerate(tokens):
        if i in used or parse(a["text"]):
            continue
        ha = a["bbox"][3] - a["bbox"][1]
        wa = a["bbox"][2] - a["bbox"][0]
        for j, b in enumerate(tokens):
            if j == i or j in used or parse(b["text"]):
                continue
            # same line
            vo = min(a["bbox"][3], b["bbox"][3]) - max(a["bbox"][1], b["bbox"][1])
            gap = b["bbox"][0] - a["bbox"][2]
            if vo > 0.6 * ha and 0 <= gap < 0.8 * ha and parse(a["text"] + b["text"]):
                out.append(_union(a, b, _clean(a["text"] + b["text"])))
                used.update({i, j})
                break
            # stacked: system part above unit part
            ho = min(a["bbox"][2], b["bbox"][2]) - max(a["bbox"][0], b["bbox"][0])
            vgap = b["bbox"][1] - a["bbox"][3]
            wb = b["bbox"][2] - b["bbox"][0]
            if (SYSTEM_PART.match(_clean(a["text"])) and UNIT_PART.match(_clean(b["text"]))
                    and ho > 0.5 * min(wa, wb) and -0.3 * ha <= vgap < 1.0 * ha):
                joined = _clean(a["text"]) + _clean(b["text"])
                if parse(joined):
                    out.append(_union(a, b, joined))
                    used.update({i, j})
                    break
    return [t for k, t in enumerate(tokens) if k not in used] + out


def text_layer_tokens(page, dpi):
    words = page.get_text("words")
    s = dpi / 72
    return [{"text": w[4], "bbox_px": [w[0] * s, w[1] * s, w[2] * s, w[3] * s], "score": 1.0,
             "source": "pdf_text", "rotation": 0} for w in words]


def ocr_tokens(engine, gray, batch=8):
    h, w = gray.shape
    result, n_tiles = [], 0
    for rot in (0, 90):
        img = gray if rot == 0 else np.ascontiguousarray(np.rot90(gray, -1))  # 90 deg clockwise
        ih, iw = img.shape
        grid = tiles(ih, iw)
        n_tiles += len(grid)
        tokens = []
        for i in range(0, len(grid), batch):
            chunk = grid[i:i + batch]
            crops = [np.dstack([img[y0:y1, x0:x1]] * 3) for x0, y0, x1, y1 in chunk]
            for (x0, y0, _, _), found in zip(chunk, engine(crops)):
                for text, score, poly in found:
                    if not str(text).strip():
                        continue
                    p = np.asarray(poly, float).reshape(-1, 2) + [x0, y0]
                    tokens.append({"text": str(text), "score": float(score), "poly": p,
                                   "bbox": [p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()]})
        for t in _merge_split(_dedupe(tokens)):
            x0, y0, x1, y1 = t["bbox"]
            if rot == 90:  # rotated frame (x', y') -> original (x, y) = (y', h - 1 - x')
                x0, y0, x1, y1 = y0, h - 1 - x1, y1, h - 1 - x0
            result.append({"text": t["text"], "bbox_px": [float(x0), float(y0), float(x1), float(y1)],
                           "score": t["score"], "source": "ocr", "rotation": rot,
                           "merged": t.get("merged", False)})
    return result, n_tiles
