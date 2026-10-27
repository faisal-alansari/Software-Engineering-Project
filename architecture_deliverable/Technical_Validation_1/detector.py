"""Tiled dimtri009 RF-DETR detection (ADR-016): overlapping tiles, keep threshold, per-class NMS."""
import numpy as np
import torch
from torchvision.ops import batched_nms

from models import PROJECT_TYPE, RFDETR_CLASSES
from ocr import tiles

KEEP, ACCEPT, NMS_IOU, OVERLAP = 0.30, 0.60, 0.5, 0.2
NOT_EQUIPMENT = {"Not_used", "Pipe_Insulation_or_Tracing", "Flow_Arrow"}


def detect(model, gray, tile=1280, batch=8):
    h, w = gray.shape
    boxes, scores, classes = [], [], []
    step = int(tile * (1 - OVERLAP))
    grid = tiles(h, w, tile, step)
    for i in range(0, len(grid), batch):
        chunk = grid[i:i + batch]
        imgs = [np.dstack([gray[y0:y1, x0:x1]] * 3) for x0, y0, x1, y1 in chunk]
        preds = model.predict(imgs, threshold=KEEP)
        preds = preds if isinstance(preds, list) else [preds]
        for (x0, y0, _, _), d in zip(chunk, preds):
            if len(d) == 0:
                continue
            boxes.append(d.xyxy + [x0, y0, x0, y0])
            scores.append(d.confidence)
            classes.append(d.class_id)
    if not boxes:
        return [], len(grid)
    b = torch.tensor(np.concatenate(boxes), dtype=torch.float32)
    s = torch.tensor(np.concatenate(scores), dtype=torch.float32)
    c = torch.tensor(np.concatenate(classes), dtype=torch.int64)
    keep = batched_nms(b, s, c, NMS_IOU).numpy()
    dets = []
    for k in keep:
        name = RFDETR_CLASSES.get(int(c[k]), f"class_{int(c[k])}")
        if name in NOT_EQUIPMENT:
            continue
        dets.append({"source": "rfdetr", "raw_class": name, "project_type": PROJECT_TYPE.get(name, "unsupported"),
                     "bbox_px": [float(x) for x in b[k]], "score": float(s[k])})
    return dets, len(grid)

