"""Stage 5: look at the model's mistakes on the val set (never the test set).

A prediction and a label "match" when their boxes overlap with IoU >= 0.5.
  match, same class      -> correct (true positive)
  match, other class     -> class mix-up
  prediction, no match   -> false alarm (false positive)
  label, no match        -> missed tag (false negative)
"""

import json

from ultralytics import YOLO

from pid_kks import config, visualize

IOU_MATCH = 0.5
EDGE_PX = 3  # a box this close to the tile border was cut by the tiling
SMALL_PX = 41  # tags with a short side below this are the smallest 5%


def _iou(a: list[float], b: list[float]) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    inter = w * h
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def _read_labels(image_path: str) -> list[dict]:
    label = image_path.replace("/images/", "/labels/").replace(".png", ".txt")
    boxes = []
    for line in open(label).read().splitlines():
        c, xc, yc, w, h = (float(v) for v in line.split())
        xc, yc, w, h = (v * config.TILE_SIZE for v in (xc, yc, w, h))
        boxes.append({"cls": int(c), "box": [xc - w / 2, yc - h / 2, xc + w / 2, yc + h / 2]})
    return boxes


def predict_val(weights: str = "baseline") -> list[dict]:
    """Predict every val tile once with a very low confidence; saved so later steps can reuse it."""
    out = config.RUNS_DIR / weights / "val_predictions.json"
    if out.exists():
        return json.loads(out.read_text())
    model = YOLO(config.RUNS_DIR / weights / "weights" / "best.pt")
    paths = [str(config.DATA_DIR / p) for p in (config.DATA_DIR / "val.txt").read_text().split()]
    tiles = []
    for i in range(0, len(paths), 16):
        batch = paths[i : i + 16]
        results = model.predict(batch, imgsz=config.TRAIN_SETTINGS["imgsz"], conf=0.01, device="mps", verbose=False)
        for path, r in zip(batch, results, strict=True):
            boxes = zip(r.boxes.xyxy.tolist(), r.boxes.cls.tolist(), r.boxes.conf.tolist(), strict=True)
            preds = [{"cls": int(c), "conf": float(p), "box": b} for b, c, p in boxes]
            tiles.append({"path": path, "labels": _read_labels(path), "preds": preds})
    out.write_text(json.dumps(tiles))
    return tiles


def match_tile(tile: dict, conf: float) -> dict[str, list]:
    """Greedy matching, most confident prediction first."""
    preds = sorted((p for p in tile["preds"] if p["conf"] >= conf), key=lambda p: -p["conf"])
    free = list(range(len(tile["labels"])))
    result = {"tp": [], "mixup": [], "fp": [], "fn": []}
    for p in preds:
        best = max(free, key=lambda j: _iou(p["box"], tile["labels"][j]["box"]), default=None)
        if best is not None and _iou(p["box"], tile["labels"][best]["box"]) >= IOU_MATCH:
            free.remove(best)
            kind = "tp" if p["cls"] == tile["labels"][best]["cls"] else "mixup"
            result[kind].append({"pred": p, "label": tile["labels"][best]})
        else:
            result["fp"].append({"pred": p})
    result["fn"] = [{"label": tile["labels"][j]} for j in free]
    return result


def _hints(box: list[float]) -> tuple[bool, bool]:
    at_edge = min(box[0], box[1]) <= EDGE_PX or max(box[2], box[3]) >= config.TILE_SIZE - EDGE_PX
    small = min(box[2] - box[0], box[3] - box[1]) < SMALL_PX
    return at_edge, small


def mistakes(conf: float = 0.25) -> None:
    """Step 5.1 — count the mistakes at several thresholds, and draw the ones at `conf`."""
    tiles = predict_val()
    n_labels = sum(len(t["labels"]) for t in tiles)
    print(f"val: {len(tiles)} tiles, {n_labels} tag instances\n")
    print("conf  | correct | mix-ups | false alarms | missed | precision | recall")
    for c in (0.05, 0.1, 0.25, 0.5, 0.75):
        r = [match_tile(t, c) for t in tiles]
        tp, mix, fp, fn = (sum(len(x[k]) for x in r) for k in ("tp", "mixup", "fp", "fn"))
        print(
            f"{c:5.2f} | {tp:7} | {mix:7} | {fp:12} | {fn:6} | {tp / max(tp + mix + fp, 1):9.3f} | {tp / n_labels:6.3f}"
        )

    found = {"fn": [], "fp": [], "mixup": []}
    for t in tiles:
        r = match_tile(t, conf)
        for kind in found:
            for m in r[kind]:
                found[kind].append({"path": t["path"], **m})

    print(f"\nMistakes at conf {conf} (per drawing, and how many touch a tile edge / are small tags):")
    for kind, name in (("fn", "missed"), ("fp", "false alarms"), ("mixup", "mix-ups")):
        items = found[kind]
        hints = [_hints((m.get("label") or m["pred"])["box"]) for m in items]
        per_task: dict[str, int] = {}
        for m in sorted(items, key=lambda m: m["path"]):
            task = m["path"].split("/tiles/task_")[1][:2]
            per_task[task] = per_task.get(task, 0) + 1
        edge, small = sum(h[0] for h in hints), sum(h[1] for h in hints)
        print(f"  {name:12} {len(items):3} | at tile edge {edge:3} | small {small:3} | per drawing {per_task}")
        visualize.mistake_sheet(items, f"s5_1_{kind}.png", f"{name} at conf {conf}")
