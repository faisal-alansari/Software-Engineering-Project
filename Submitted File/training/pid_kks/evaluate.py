"""Stage 5: look at the model's mistakes on the val set (never the test set).

A prediction and a label "match" when their boxes overlap with IoU >= 0.5.
  match, same class      -> correct (true positive)
  match, other class     -> class mix-up
  prediction, no match   -> false alarm (false positive)
  label, no match        -> missed tag (false negative)
"""

import csv
import json

from ultralytics import YOLO

from pid_kks import config, visualize
from pid_kks.tiling import rescale_factor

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


def predict_tiles(split: str, weights: str = config.FINAL_WEIGHTS) -> list[dict]:
    """Predict every tile of a split once (very low confidence); saved so later steps can reuse it."""
    out = config.RUNS_DIR / weights / f"predictions_{split}.json"
    if out.exists():
        return json.loads(out.read_text())
    model = YOLO(config.RUNS_DIR / weights / "weights" / "best.pt")
    paths = [str(config.DATA_DIR / p) for p in (config.DATA_DIR / f"{split}.txt").read_text().split()]
    tiles = []
    for i in range(0, len(paths), 16):
        batch = paths[i : i + 16]
        results = model.predict(batch, device="mps", **config.PREDICT_SETTINGS)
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


def mistakes(conf: float = 0.25, weights: str = config.FINAL_WEIGHTS) -> None:
    """Step 5.1 — count the mistakes at several thresholds, and draw the ones at `conf`."""
    tiles = predict_tiles("val", weights)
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
        visualize.mistake_sheet(items, f"s5_1_{weights}_{kind}.png", f"{weights}: {name} at conf {conf}")


def _to_drawing_pct(box: list[float], tile: dict, sizes: dict) -> list[float]:
    """Tile pixel box -> box on the whole drawing in % (same units as Label Studio)."""
    task, x0, y0 = tile["task"], tile["x0"], tile["y0"]
    w, h = sizes[task]
    s = rescale_factor(w, h)
    return [(box[0] + x0) / (w * s) * 100, (box[1] + y0) / (h * s) * 100,
            (box[2] + x0) / (w * s) * 100, (box[3] + y0) / (h * s) * 100]  # fmt: skip


def _studio_boxes() -> dict[int, list[dict]]:
    """Label Studio boxes per task, as [x1, y1, x2, y2] in %, with their box id."""
    out = {}
    for t in json.loads(config.LABEL_STUDIO_EXPORT.read_text()):
        out[t["id"]] = [{"id": r["id"], "cls": r["value"]["rectanglelabels"][0],
                         "box": [r["value"]["x"], r["value"]["y"], r["value"]["x"] + r["value"]["width"],
                                 r["value"]["y"] + r["value"]["height"]]}
                        for r in t["annotations"][0]["result"]]  # fmt: skip
    return out


def disagreements(conf: float = 0.25, extra_conf: float = 0.5) -> None:
    """Step 5.1c — every tag where the model and the label disagree, on the train and val drawings."""
    sizes = {int(r["task"]): (int(r["width"]), int(r["height"])) for r in csv.DictReader(open(config.DRAWINGS_CSV))}
    offsets = {
        r["tile"]: (int(r["task"]), int(r["x0"]), int(r["y0"])) for r in csv.DictReader(open(config.TILES_INDEX_CSV))
    }
    studio = _studio_boxes()
    names = {0: "Control Valve", 1: "Instrument DCS"}

    rows, pictures = [], {"class": [], "missed": [], "extra": []}
    for split in ("train", "val"):
        votes: dict[tuple[int, str], dict] = {}  # one entry per Label Studio box
        extras: list[dict] = []
        for tile in predict_tiles(split):
            task, x0, y0 = offsets[tile["path"].rsplit("/", 1)[1][:-4]]
            where = {"task": task, "x0": x0, "y0": y0}
            r = match_tile(tile, conf)
            for kind, items in (("same", r["tp"]), ("other", r["mixup"]), ("none", r["fn"])):
                for m in items:
                    pct = _to_drawing_pct(m["label"]["box"], where, sizes)
                    sbox = max(studio[task], key=lambda b: _iou(pct, b["box"]))
                    v = votes.setdefault((task, sbox["id"]), {"split": split, "studio": sbox, "same": 0, "other": [],
                                                              "none": 0, "example": None})  # fmt: skip
                    if kind == "other":
                        v["other"].append(m["pred"]["conf"])
                    else:
                        v[kind] += 1
                    if kind != "same" and (v["example"] is None or kind == "other"):
                        v["example"] = {"path": tile["path"], **m}
            for m in r["fp"]:
                if m["pred"]["conf"] >= extra_conf:
                    pct = _to_drawing_pct(m["pred"]["box"], where, sizes)
                    same = [e for e in extras if e["task"] == task and _iou(pct, e["pct"]) > 0.3]
                    if same:
                        if m["pred"]["conf"] > same[0]["conf"]:
                            same[0].update(conf=m["pred"]["conf"], pct=pct, example={"path": tile["path"], **m})
                    else:
                        extras.append({"task": task, "pct": pct, "conf": m["pred"]["conf"], "cls": m["pred"]["cls"],
                                       "example": {"path": tile["path"], **m}})  # fmt: skip

        for (task, box_id), v in sorted(votes.items()):
            b = v["studio"]
            if len(v["other"]) > v["same"]:
                kind, model_cls, c = "class", names[1 - config.CLASS_NAMES.index(b["cls"])], max(v["other"])
            elif v["same"] == 0 and not v["other"]:
                kind, model_cls, c = "missed", "", 0.0
            else:
                continue
            rows.append(
                [split, task, kind, box_id, b["cls"], model_cls, f"{c:.2f}", *(f"{x:.2f}" for x in b["box"][:2])]
            )
            pictures[kind].append({**v["example"], "caption": f"task {task} {box_id} ({b['cls'][:5]})"})
        for e in extras:
            rows.append([split, e["task"], "extra", "", "", names[e["cls"]], f"{e['conf']:.2f}",
                         f"{e['pct'][0]:.2f}", f"{e['pct'][1]:.2f}"])  # fmt: skip
            pictures["extra"].append(
                {**e["example"], "caption": f"task {e['task']} x={e['pct'][0]:.1f}% y={e['pct'][1]:.1f}%"}
            )

    out = config.OUTPUTS_DIR / "s5_1c_disagreements.csv"
    with open(out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["split", "task", "kind", "studio_box_id", "label", "model", "conf", "x_pct", "y_pct"])
        writer.writerows(rows)
    print(f"saved {out}")
    for kind, text in (
        ("class", "class differs"),
        ("missed", "label not found by model"),
        ("extra", "model box, no label"),
    ):
        per_split = {s: sum(1 for r in rows if r[0] == s and r[2] == kind) for s in ("train", "val")}
        print(f"  {text:26} train {per_split['train']:3} | val {per_split['val']:3}")
        visualize.mistake_sheet(pictures[kind], f"s5_1c_{kind}.png", text, limit=120)


def threshold(weights: str = config.FINAL_WEIGHTS) -> None:
    """Step 5.2 — confidences of real tags vs false alarms on val, to choose the threshold."""
    tiles = predict_tiles("val", weights)
    found = {0: [], 1: []}  # confidence of the best prediction on each real tag, per class
    wrong_class, false_alarms = [], []
    for t in tiles:
        r = match_tile(t, 0.01)
        for m in r["tp"]:
            found[m["label"]["cls"]].append(m["pred"]["conf"])
        wrong_class += [m["pred"]["conf"] for m in r["mixup"]]
        false_alarms += [m["pred"]["conf"] for m in r["fp"]]
    real = found[0] + found[1]
    n = sum(len(t["labels"]) for t in tiles)
    print(f"val: {n} tag instances | found with the right class (any confidence): {len(real)} | "
          f"wrong class: {len(wrong_class)} | never found: {n - len(real) - len(wrong_class)}")  # fmt: skip
    for c, name in enumerate(config.CLASS_NAMES):
        lows = sorted(found[c])[:3]
        print(f"  {name:15} lowest confidences of real tags: {', '.join(f'{v:.3f}' for v in lows)}")
    highs = sorted(false_alarms, reverse=True)[:5]
    print(f"  false alarms: {len(false_alarms)} | highest confidences: {', '.join(f'{v:.3f}' for v in highs)}")
    print(f"  safe zone (keeps every real tag, drops every false alarm): {max(false_alarms):.3f} .. {min(real):.3f}\n")

    print("thresh | real tags kept | missed | false alarms | precision | recall | F1")
    f1s = {}
    for th in (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
        kept = sum(v >= th for v in real)
        fa = sum(v >= th for v in false_alarms) + sum(v >= th for v in wrong_class)
        p, rc = kept / max(kept + fa, 1), kept / n
        f1 = 2 * p * rc / max(p + rc, 1e-9)
        f1s[th] = f1
        print(f"{th:6.2f} | {kept:14} | {n - kept:6} | {fa:12} | {p:9.3f} | {rc:6.3f} | {f1:.4f}")
    top = [th for th, f in f1s.items() if f == max(f1s.values())]
    print(f"\nF1 is highest (= {max(f1s.values()):.4f}) for thresholds {min(top)} .. {max(top)}")
    visualize.confidence_plot(real, false_alarms, "s5_2_confidences.png")
