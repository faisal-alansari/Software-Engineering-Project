"""Major-equipment detectors using the exemplar library (ADR-017 and its alternative).
  Owl:      OWLv2 one-shot image-guided detection; each exemplar is embedded once and scored
            against every 960 px tile in one pass (same computation as image_guided_detection).
  Template: OpenCV multi-scale (0.8-1.25) normalised cross-correlation, 4 rotations."""
import cv2
import numpy as np
import torch
from torchvision.ops import batched_nms

from common import DATA
from ocr import tiles

LOW_DPI, TILE, STEP = 150, 960, 720
OWL_REL_THRESHOLD = 0.60          # Phase 3: 0.60 x the class's self-match score
TM_THRESHOLD = 0.60               # NCC threshold for template matching (fixed before the run)
TM_SCALES = (0.8, 0.9, 1.0, 1.1, 1.25)
NMS_IOU = 0.5


def load_library():
    import json
    manifest = json.load(open(DATA / "exemplars" / "manifest.json"))
    exemplars = [(e["class"], cv2.imread(str(DATA / "exemplars" / f"{e['name']}_150.png"), cv2.IMREAD_GRAYSCALE))
                 for e in manifest["entries"]]
    return manifest["version"], exemplars


def nms(dets):
    if not dets:
        return []
    b = torch.tensor([d["bbox_px"] for d in dets], dtype=torch.float32)
    s = torch.tensor([d["score"] for d in dets])
    index = {t: i for i, t in enumerate(sorted({d["project_type"] for d in dets}))}
    c = torch.tensor([index[d["project_type"]] for d in dets])
    return [dets[i] for i in batched_nms(b, s, c, NMS_IOU).tolist()]


class Owl:
    def __init__(self, exemplars):
        self.exemplars = exemplars
        from models import load_owlv2
        self.dev = "mps" if torch.backends.mps.is_available() else "cpu"
        self.proc, self.model = load_owlv2(self.dev)
        # Box-conditioned query (OWL-ViT paper): the exemplar is placed at native size on a white
        # tile and the class embedding of the predicted box with the highest IoU to it is used.
        # (Run 1 used the transformers default, the highest-objectness box; its scores saturated.)
        q = []
        for _, img in exemplars:
            canvas, (x0, y0, x1, y1) = self._place(img)
            px = self.proc(images=np.dstack([canvas] * 3), return_tensors="pt")["pixel_values"].to(self.dev)
            with torch.no_grad():
                fmap, _ = self.model.image_embedder(pixel_values=px)
                feats = fmap.reshape(1, -1, fmap.shape[-1])
                _, class_embeds = self.model.class_predictor(feats)
                boxes = self.model.box_predictor(feats, fmap)[0]
            cx, cy, w, h = (boxes * TILE).unbind(-1)
            bx0, by0, bx1, by1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
            iw = (torch.minimum(bx1, torch.tensor(float(x1))) - torch.maximum(bx0, torch.tensor(float(x0)))).clamp(min=0)
            ih = (torch.minimum(by1, torch.tensor(float(y1))) - torch.maximum(by0, torch.tensor(float(y0)))).clamp(min=0)
            inter = iw * ih
            iou = inter / ((bx1 - bx0) * (by1 - by0) + (x1 - x0) * (y1 - y0) - inter)
            q.append(class_embeds[0, int(iou.argmax())][None])
        self.query = torch.cat(q).unsqueeze(0)                    # [1, Q, D]
        # self-match: each exemplar pasted at native size on a white tile
        self.self_score = []
        for k, (_, img) in enumerate(exemplars):
            canvas, _ = self._place(img)
            scores, _ = self._score(canvas)
            self.self_score.append(float(scores[:, k].max()))
        classes = sorted({c for c, _ in exemplars})
        per_class = {c: np.median([s for (cc, _), s in zip(exemplars, self.self_score) if cc == c]) for c in classes}
        self.thr = torch.tensor([OWL_REL_THRESHOLD * per_class[c] for c, _ in exemplars])

    @staticmethod
    def _place(img):
        canvas = np.full((TILE, TILE), 255, np.uint8)
        h, w = img.shape[0], min(img.shape[1], TILE - 200)
        y0, x0 = (TILE - h) // 2, (TILE - w) // 2
        canvas[y0:y0 + h, x0:x0 + w] = img[:, :w]
        return canvas, (x0, y0, x0 + w, y0 + h)

    def _score(self, tile):
        px = self.proc(images=np.dstack([tile] * 3), return_tensors="pt")["pixel_values"].to(self.dev)
        with torch.no_grad():
            fmap, _ = self.model.image_embedder(pixel_values=px)
            feats = fmap.reshape(1, -1, fmap.shape[-1])
            logits, _ = self.model.class_predictor(image_feats=feats, query_embeds=self.query)
            boxes = self.model.box_predictor(feats, fmap)
        return torch.sigmoid(logits[0]).cpu(), boxes[0].cpu()        # [P, Q], [P, 4] cxcywh 0-1

    def detect(self, low, scale):
        dets = []
        for x0, y0, x1, y1 in tiles(*low.shape, TILE, STEP):
            tile = np.full((TILE, TILE), 255, np.uint8)
            tile[:y1 - y0, :x1 - x0] = low[y0:y1, x0:x1]
            scores, boxes = self._score(tile)
            hits = (scores >= self.thr).nonzero()
            for p, q in hits.tolist():
                cx, cy, w, h = (boxes[p] * TILE).tolist()
                bb = [(x0 + cx - w / 2) * scale, (y0 + cy - h / 2) * scale,
                      (x0 + cx + w / 2) * scale, (y0 + cy + h / 2) * scale]
                dets.append({"source": "owlv2", "project_type": self.exemplars[q][0], "bbox_px": bb,
                             "score": float(scores[p, q]), "exemplar": q})
        return nms(dets)


class Template:
    def __init__(self, exemplars):
        self.templates = []
        for k, (c, img) in enumerate(exemplars):
            for rot in range(4):
                r = np.ascontiguousarray(np.rot90(img, rot))
                for s in TM_SCALES:
                    t = cv2.resize(r, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
                    if min(t.shape) >= 8:
                        self.templates.append((c, k, t))

    def detect(self, low, scale):
        dets = []
        for c, k, t in self.templates:
            if t.shape[0] >= low.shape[0] or t.shape[1] >= low.shape[1]:
                continue
            res = cv2.matchTemplate(low, t, cv2.TM_CCOEFF_NORMED)
            ys, xs = np.where(res >= TM_THRESHOLD)
            if len(xs) > 5000:                     # degenerate template (e.g. mostly white)
                keep = np.argsort(res[ys, xs])[-5000:]
                ys, xs = ys[keep], xs[keep]
            h, w = t.shape
            for y, x in zip(ys, xs):
                dets.append({"source": "template", "project_type": c, "exemplar": k, "score": float(res[y, x]),
                             "bbox_px": [x * scale, y * scale, (x + w) * scale, (y + h) * scale]})
        return nms(dets)
