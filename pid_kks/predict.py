"""Step 5.3 — predict on whole drawings and score them.

1. Rescale the drawing and cut it into the same tiles as in training (tiling.rescaled_drawing).
2. Predict every tile (agnostic NMS, very low confidence, so mAP can be computed too).
3. Move each box back to the drawing and merge duplicates from overlapping tiles: boxes that do
   not touch their tile's edge go first (a tag is always fully inside at least one tile), then
   by confidence; a box mostly inside an already kept box is dropped.
4. Score against the labels of the whole drawing: counts at config.FINAL_CONF, and mAP50 / mAP50-95.
"""

import csv
import json

import numpy as np
from ultralytics import YOLO

from pid_kks import config, visualize
from pid_kks.dataset import open_drawing, read_boxes
from pid_kks.evaluate import EDGE_PX, _iou, match_tile
from pid_kks.tiling import rescaled_drawing, tile_starts


def _overlap_of_smaller(a: list[float], b: list[float]) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    return w * h / min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))


def predict_drawing(model: YOLO, task: int) -> list[dict]:
    """All boxes on one drawing, in pixels of the original image."""
    image, scale = rescaled_drawing(task)
    H, W = image.shape
    size = config.TILE_SIZE
    starts = [(x0, y0) for y0 in tile_starts(H) for x0 in tile_starts(W)]
    boxes = []
    for i in range(0, len(starts), 16):
        batch = starts[i : i + 16]
        tiles = [np.stack([image[y : y + size, x : x + size]] * 3, axis=-1) for x, y in batch]
        for (x0, y0), r in zip(batch, model.predict(tiles, device="mps", **config.PREDICT_SETTINGS), strict=True):
            for b, c, p in zip(r.boxes.xyxy.tolist(), r.boxes.cls.tolist(), r.boxes.conf.tolist(), strict=True):
                # touches an inner tile edge (a drawing border is not a cut)
                at_edge = (
                    (b[0] <= EDGE_PX and x0 > 0)
                    or (b[1] <= EDGE_PX and y0 > 0)
                    or (b[2] >= size - EDGE_PX and x0 + size < W)
                    or (b[3] >= size - EDGE_PX and y0 + size < H)
                )
                box = [(b[0] + x0) / scale, (b[1] + y0) / scale, (b[2] + x0) / scale, (b[3] + y0) / scale]
                boxes.append({"cls": int(c), "conf": float(p), "box": box, "at_edge": at_edge})
    kept = []
    for b in sorted(boxes, key=lambda b: (b["at_edge"], -b["conf"])):
        if all(_overlap_of_smaller(b["box"], k["box"]) <= config.MERGE_OVERLAP for k in kept):
            kept.append(b)
    return kept


def _labels(task: int, W: int, H: int) -> list[dict]:
    return [{"cls": c, "box": [(x - w / 2) * W, (y - h / 2) * H, (x + w / 2) * W, (y + h / 2) * H]}
            for c, x, y, w, h in read_boxes(task, config.LABELS_DIR)]  # fmt: skip


def _average_precision(drawings: list[dict], cls: int, iou: float) -> float:
    """COCO-style AP (101 recall points) for one class at one IoU threshold."""
    preds = sorted(
        ((d["task"], p) for d in drawings for p in d["preds"] if p["cls"] == cls), key=lambda x: -x[1]["conf"]
    )
    labels = {d["task"]: [g for g in d["labels"] if g["cls"] == cls] for d in drawings}
    n = sum(len(v) for v in labels.values())
    used = {t: [False] * len(v) for t, v in labels.items()}
    tp = []
    for task, p in preds:
        ious = [_iou(p["box"], g["box"]) if not used[task][j] else -1 for j, g in enumerate(labels[task])]
        j = int(np.argmax(ious)) if ious else -1
        hit = j >= 0 and ious[j] >= iou
        if hit:
            used[task][j] = True
        tp.append(hit)
    tp = np.array(tp, dtype=float)
    recall = np.cumsum(tp) / max(n, 1)
    precision = np.cumsum(tp) / np.arange(1, len(tp) + 1)
    precision = np.maximum.accumulate(precision[::-1])[::-1] if len(tp) else precision
    return float(np.mean([precision[recall >= r].max() if (recall >= r).any() else 0 for r in np.linspace(0, 1, 101)]))


def evaluate_drawings(split: str, weights: str = config.FINAL_WEIGHTS, conf: float = config.FINAL_CONF) -> None:
    tasks = config.SPLIT[split]
    model = YOLO(config.RUNS_DIR / weights / "weights" / "best.pt")
    drawings = []
    for task in tasks:
        W, H = open_drawing(task).size
        drawings.append({"task": task, "labels": _labels(task, W, H), "preds": predict_drawing(model, task)})
    (config.RUNS_DIR / weights / f"drawings_{split}.json").write_text(json.dumps(drawings))

    print(f"{split}: {len(tasks)} whole drawings | model {weights} | threshold {conf}\n")
    print("task | tags | correct | mix-ups | false alarms | missed")
    total = np.zeros(5, dtype=int)
    for d in drawings:
        r = match_tile(d, conf)
        row = np.array([len(d["labels"]), len(r["tp"]), len(r["mixup"]), len(r["fp"]), len(r["fn"])])
        total += row
        print(f"{d['task']:4} | {row[0]:4} | {row[1]:7} | {row[2]:7} | {row[3]:12} | {row[4]:6}")
        visualize.drawing_result(d["task"], r, f"s5_3_{split}/task{d['task']:02}.png")
    n, tp, mix, fp, fn = total
    print(f"all  | {n:4} | {tp:7} | {mix:7} | {fp:12} | {fn:6}")
    print(f"\nprecision {tp / max(tp + mix + fp, 1):.4f} | recall {tp / n:.4f}  (at threshold {conf})")
    tiers = {int(r["task"]): r["tier"] for r in csv.DictReader(open(config.DRAWINGS_CSV))}
    print("\nper tier | drawings | tags | correct | mix-ups | false alarms | missed")
    for tier in ("high", "medium", "low"):
        rows = [(d, match_tile(d, conf)) for d in drawings if tiers[d["task"]] == tier]
        if rows:
            k = [sum(len(r[x]) for _, r in rows) for x in ("tp", "mixup", "fp", "fn")]
            print(f"{tier:8} | {len(rows):8} | {sum(len(d['labels']) for d, _ in rows):4} | {k[0]:7} | {k[1]:7} | "
                  f"{k[2]:12} | {k[3]:6}")  # fmt: skip
    for c, name in enumerate(config.CLASS_NAMES):
        ap50 = _average_precision(drawings, c, 0.5)
        ap = np.mean([_average_precision(drawings, c, t) for t in np.arange(0.5, 0.96, 0.05)])
        print(f"{name:15} AP50 {ap50:.4f} | AP50-95 {ap:.4f}")
    maps = [[_average_precision(drawings, c, t) for t in np.arange(0.5, 0.96, 0.05)] for c in (0, 1)]
    print(f"{'all':15} mAP50 {np.mean([m[0] for m in maps]):.4f} | mAP50-95 {np.mean(maps):.4f}")
