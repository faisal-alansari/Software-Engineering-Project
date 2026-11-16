"""Stage 1 — understand the data (plus the rescale-rule comparison of Step 2.2).

These functions only read the raw data and print findings; `drawing_table` also
writes data/drawings.csv, the input for the split in Stage 3.
"""

import csv
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import median

from PIL import Image

from pid_kks import config
from pid_kks.dataset import Box, image_path, png_size, read_boxes, read_label_rows, task_images


def _percentile(values: list[float], p: float) -> float:
    s = sorted(values)
    return s[int(p / 100 * (len(s) - 1))]


def inventory() -> None:
    """Step 1.1 — images and labels match, and every label line is valid."""
    images = {p.stem for p in config.IMAGES_DIR.glob("*.png")}
    labels = {p.stem for p in config.RAW_LABELS_DIR.glob("*.txt")}
    print("A1  images:", len(images), "| labels:", len(labels))
    print("    images without label:", sorted(images - labels) or "none")
    print("    labels without image:", sorted(labels - images) or "none")

    class_counts, bad_lines, out_of_range, empty_files, per_image = Counter(), [], [], [], {}
    for stem in sorted(labels):
        rows = read_label_rows(config.RAW_LABELS_DIR / f"{stem}.txt")
        per_image[stem] = len(rows)
        if not rows:
            empty_files.append(stem)
        for row in rows:
            if len(row) != 5:
                bad_lines.append((stem, row))
                continue
            class_counts[int(row[0])] += 1
            if not all(0 <= float(v) <= 1 for v in row[1:]):
                out_of_range.append((stem, row))

    print("A2  lines without exactly 5 values:", len(bad_lines))
    print("A3  boxes per class id:", dict(class_counts), "| total:", sum(class_counts.values()))
    print("A4  boxes with coordinates outside 0-1:", len(out_of_range))
    print("A5  empty label files:", empty_files or "none")
    counts = sorted(per_image.values())
    print(f"\nboxes per drawing  min {counts[0]} | median {counts[len(counts) // 2]} | max {counts[-1]}")


def sizes() -> None:
    """Step 1.2 — drawing sizes, tag sizes in pixels, and tag size if the whole sheet were resized."""
    rows, all_w, all_h = [], [], []
    for task in sorted(task_images()):
        W, H = png_size(image_path(task))
        boxes = read_boxes(task)
        ws, hs = [b[3] * W for b in boxes], [b[4] * H for b in boxes]
        all_w += ws
        all_h += hs
        rows.append((task, W, H, len(boxes), median(ws), median(hs)))

    print("task |  width x height | boxes | median tag w x h (px)")
    for t, W, H, n, mw, mh in rows:
        flag = "  <- portrait" if H > W else ""
        print(f"{t:4} | {W:6} x {H:6}  | {n:5} | {mw:5.0f} x {mh:4.0f}{flag}")

    widths = [r[1] for r in rows]
    print("\nA1  drawing width  min", min(widths), "| median", median(widths), "| max", max(widths))
    print("A2  portrait drawings (tasks):", [r[0] for r in rows if r[2] > r[1]])
    for target in (640, 1280):
        small = []
        for _, W, H, n, mw, mh in rows:
            small += [min(mw, mh) * target / max(W, H)] * n
        under10 = sum(v < 10 for v in small) / len(small) * 100
        print(
            f"A3  whole drawing -> {target}px: tag short side median {median(small):.1f}px | "
            f"{under10:.0f}% of tags under 10px"
        )
    for name, vals in (("width ", all_w), ("height", all_h)):
        print(
            f"A4  tag {name} (px)  p5 {_percentile(vals, 5):.0f} | median {median(vals):.0f} | "
            f"p95 {_percentile(vals, 95):.0f} | max {max(vals):.0f}"
        )


def _tier(n_boxes: int) -> str:
    if n_boxes >= config.TIER_HIGH_MIN:
        return "high"
    return "medium" if n_boxes >= config.TIER_MEDIUM_MIN else "low"


def _group_of() -> dict[int, str]:
    return {t: f"G{i:02d}" for i, group in enumerate(config.GROUPS, 1) for t in group}


def drawing_table() -> list[dict]:
    """Step 1.4 — one row per drawing (raw labels), written to data/drawings.csv."""
    group_of = _group_of()
    rows = []
    for task, name in sorted(task_images().items()):
        im = Image.open(image_path(task))
        W, H = im.size
        dpi = round(im.info.get("dpi", (0, 0))[0])
        boxes = read_boxes(task)
        n = len(boxes)
        valves = sum(b[0] == 4 for b in boxes)
        tag_h_px = median(b[4] * H for b in boxes)
        rows.append(dict(
            task=task, image=name, width=W, height=H, mode=im.mode, dpi=dpi,
            sheet_mm=f"{W / dpi * 25.4:.0f}x{H / dpi * 25.4:.0f}" if dpi else "",
            boxes=n, valves=valves, instruments=n - valves, valve_pct=round(100 * valves / n),
            tier=_tier(n), group=group_of.get(task, f"S{task:02d}"),
            family=config.FAMILY.get(task, config.DEFAULT_FAMILY), template=config.TEMPLATE.get(task, ""),
            tag_h_px=round(tag_h_px), tag_h_mm=round(tag_h_px / dpi * 25.4, 1) if dpi else "",
            short_side=min(W, H),
        ))  # fmt: skip

    config.DATA_DIR.mkdir(exist_ok=True)
    with open(config.DRAWINGS_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print("task  boxes  valve%  tier    group  family             mode dpi  sheet(mm)     tag_h px/mm")
    for r in rows:
        print(
            f"{r['task']:4} {r['boxes']:6} {r['valve_pct']:6}%  {r['tier']:7} {r['group']:5}  "
            f"{r['family']:18} {r['mode']:4} {r['dpi']:3}  {r['sheet_mm']:12}  {r['tag_h_px']:4} / {r['tag_h_mm']}"
        )
    pcts = [r["valve_pct"] for r in rows]
    print("\nCLASS BALANCE  valve% per drawing: min", min(pcts), "| median", median(pcts), "| max", max(pcts))
    print("  drawings with <20% valves:", [r["task"] for r in rows if r["valve_pct"] < 20])
    print("  drawings with >80% valves:", [r["task"] for r in rows if r["valve_pct"] > 80])
    return rows


def _iou(a: Box, b: Box) -> float:
    ax0, ay0, ax1, ay1 = a[1] - a[3] / 2, a[2] - a[4] / 2, a[1] + a[3] / 2, a[2] + a[4] / 2
    bx0, by0, bx1, by1 = b[1] - b[3] / 2, b[2] - b[4] / 2, b[1] + b[3] / 2, b[2] + b[4] / 2
    inter = max(0, min(ax1, bx1) - max(ax0, bx0)) * max(0, min(ay1, by1) - max(ay0, by0))
    return inter / (a[3] * a[4] + b[3] * b[4] - inter)


def quality_report() -> None:
    """Step 1.4 — copy hints, box quality, and YOLO labels vs. the Label Studio JSON."""
    tasks = sorted(task_images())
    boxes = {t: read_boxes(t) for t in tasks}
    group_of = _group_of()

    print("NEAR-DUPLICATE HINT (share of boxes with a box at almost the same relative position elsewhere)")
    sims = []
    for a, b in combinations(tasks, 2):

        def share(x: list[Box], y: list[Box]) -> float:
            return sum(any(abs(p[1] - q[1]) < 0.01 and abs(p[2] - q[2]) < 0.01 for q in y) for p in x) / len(x)

        sims.append((min(share(boxes[a], boxes[b]), share(boxes[b], boxes[a])), a, b))
    for s, a, b in sorted(sims, reverse=True)[:10]:
        same = "same group" if group_of.get(a) and group_of.get(a) == group_of.get(b) else "NOT grouped"
        print(f"  tasks {a:2} & {b:2}: {s:.0%}  ({same})")

    print("\nBOX QUALITY")
    tiny, dups, overlaps = [], [], []
    for t in tasks:
        W, H = png_size(image_path(t))
        tiny += [(t, round(b[3] * W), round(b[4] * H)) for b in boxes[t] if b[3] * W < 20 or b[4] * H < 20]
        for x, y in combinations(boxes[t], 2):
            v = _iou(x, y)
            if v > 0.7:
                dups.append((t, round(v, 2)))
            elif v > 0.1:
                overlaps.append((t, round(v, 2)))
    print("  boxes smaller than 20 px:", tiny or "none")
    print("  near-duplicate boxes (IoU>0.7):", dups or "none")
    print("  partly overlapping boxes (IoU 0.1-0.7):", overlaps or "none")

    print("\nYOLO vs LABEL STUDIO JSON")
    by_name = {Path(name).name: t for t, name in task_images().items()}
    class_id = {name: cid for cid, name in config.RAW_CLASS_IDS.items()}
    worst, count_mismatch = 0.0, []
    for item in json.loads(config.LABEL_STUDIO_EXPORT.read_text()):
        t = by_name[Path(item["data"]["image"]).name]
        results = [r for r in item["annotations"][0]["result"] if r["type"] == "rectanglelabels"]
        if len(results) != len(boxes[t]):
            count_mismatch.append((t, len(results), len(boxes[t])))
        for r in results:
            v = r["value"]
            c = class_id[v["rectanglelabels"][0]]
            xc, yc = (v["x"] + v["width"] / 2) / 100, (v["y"] + v["height"] / 2) / 100
            worst = max(worst, min(abs(xc - b[1]) + abs(yc - b[2]) for b in boxes[t] if b[0] == c))
    print("  tasks where box counts differ:", count_mismatch or "none")
    print(f"  largest centre difference between JSON and YOLO: {worst:.6f} (fraction of image)")


def scale_rules() -> None:
    """Step 2.2 — compare rescale rules by how similar they make tag sizes across sheets.

    A rule may only use what is known for a new, unlabeled drawing: its pixel size.
    """
    rows = list(csv.DictReader(open(config.DRAWINGS_CSV)))
    target = config.TARGET_SHORT_SIDE
    rules = {
        "no rescale": lambda r: 1.0,
        f"short side -> {target} px, never upscale": lambda r: min(1.0, target / int(r["short_side"])),
        "long side  -> 4961 px, never upscale": lambda r: min(1.0, 4961 / max(int(r["width"]), int(r["height"]))),
    }
    for name, rule in rules.items():
        s = sorted((int(r["tag_h_px"]) * rule(r), int(r["task"])) for r in rows)
        print(
            f"{name:40} median tag height per sheet: min {s[0][0]:4.0f} (task {s[0][1]}) | "
            f"median {median(v for v, _ in s):4.0f} | max {s[-1][0]:4.0f} (task {s[-1][1]}) | "
            f"max/min {s[-1][0] / s[0][0]:.1f}x"
        )
