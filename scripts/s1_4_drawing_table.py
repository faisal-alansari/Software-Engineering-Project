"""Step 1.4 — One table with everything we know per drawing, plus data-quality checks.

Checks: class balance per drawing, DPI / physical sheet size, related-page groups,
hidden near-duplicate drawings, box quality (tiny / duplicate boxes), and agreement
between the YOLO labels and the Label Studio JSON backup.
Writes data/drawings.csv (the input for the split in Stage 3).
"""
import csv
import json
from itertools import combinations
from pathlib import Path
from statistics import median

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
(ROOT / "data").mkdir(exist_ok=True)

# ---- related pages (README) and style families (HANDOFF) ----
# HARD groups: must stay in the same split. G01-G10 from the README; G09 extended with task 40 and
# G11/G12 added after the visual check (step 1.4b/c): 40 contains the content of 42+43,
# 27 is a redraw of 1, and 48 is the Siemens original of 25 (same seal-air system).
GROUPS = [[4, 5, 6], [7, 8, 9, 10, 11, 12], [15, 16], [18, 19], [20, 21, 22], [23, 24],
          [33, 34], [35, 36], [40, 42, 43], [49, 50], [1, 27], [25, 48]]
# SOFT group: same standard hydraulic-actuator template drawn for different systems
# (different KKS codes, near-identical layout). Recommended to keep together; decided in Stage 3.
TEMPLATE = {t: "hydraulic_actuator" for t in (4, 5, 6, 15, 16, 23, 24, 38)}
FAMILY = {1: "siemens2005", 13: "bold", 32: "rotated", 37: "rotated"}
FAMILY.update({t: "doosan_air_intake" for t in range(40, 46)})
FAMILY.update({t: "dpppg" for t in range(47, 51)})

image_of = {}
for line in (ROOT / "task_to_image.tsv").read_text().splitlines()[1:]:
    tid, name = line.split("\t")
    image_of[int(tid)] = name


def load_boxes(task):
    out = []
    for l in (ROOT / "labels" / f"{Path(image_of[task]).stem}.txt").read_text().splitlines():
        if l.strip():
            c, *v = l.split()
            out.append((int(c), *map(float, v)))
    return out


def iou(a, b):
    ax0, ay0, ax1, ay1 = a[1] - a[3] / 2, a[2] - a[4] / 2, a[1] + a[3] / 2, a[2] + a[4] / 2
    bx0, by0, bx1, by1 = b[1] - b[3] / 2, b[2] - b[4] / 2, b[1] + b[3] / 2, b[2] + b[4] / 2
    iw, ih = max(0, min(ax1, bx1) - max(ax0, bx0)), max(0, min(ay1, by1) - max(ay0, by0))
    inter = iw * ih
    return inter / (a[3] * a[4] + b[3] * b[4] - inter)


group_of = {}
for i, g in enumerate(GROUPS, 1):
    for t in g:
        group_of[t] = f"G{i:02d}"

rows, boxes_of = [], {}
for t in sorted(image_of):
    im = Image.open(ROOT / "images" / image_of[t])
    W, H = im.size
    dpi = round(im.info.get("dpi", (0, 0))[0])
    b = load_boxes(t)
    boxes_of[t] = b
    n = len(b)
    nv = sum(x[0] == 4 for x in b)
    tier = "high" if n >= 80 else "medium" if n >= 30 else "low"
    tag_h_px = median(x[4] * H for x in b)
    rows.append(dict(task=t, image=image_of[t], width=W, height=H, mode=im.mode, dpi=dpi,
                     sheet_mm=f"{W / dpi * 25.4:.0f}x{H / dpi * 25.4:.0f}" if dpi else "",
                     boxes=n, valves=nv, instruments=n - nv, valve_pct=round(100 * nv / n),
                     tier=tier, group=group_of.get(t, f"S{t:02d}"), family=FAMILY.get(t, "cne001"), template=TEMPLATE.get(t, ""),
                     tag_h_px=round(tag_h_px), tag_h_mm=round(tag_h_px / dpi * 25.4, 1) if dpi else "",
                     short_side=min(W, H)))

with open(ROOT / "data" / "drawings.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

print("task  boxes  valve%  tier    group  family             mode dpi  sheet(mm)     tag_h px/mm")
for r in rows:
    print(f"{r['task']:4} {r['boxes']:6} {r['valve_pct']:6}%  {r['tier']:7} {r['group']:5}  {r['family']:18} "
          f"{r['mode']:4} {r['dpi']:3}  {r['sheet_mm']:12}  {r['tag_h_px']:4} / {r['tag_h_mm']}")

# ---- class balance ----
pcts = [r["valve_pct"] for r in rows]
print("\nCLASS BALANCE  valve% per drawing: min", min(pcts), "| median", median(pcts), "| max", max(pcts))
print("  drawings with <20% valves:", [r["task"] for r in rows if r["valve_pct"] < 20])
print("  drawings with >80% valves:", [r["task"] for r in rows if r["valve_pct"] > 80])

# ---- related groups: do names agree? ----
print("\nGROUPS (names of grouped pages should share a drawing number)")
for g in GROUPS:
    nums = {image_of[t].split("-R-")[-1].split("-")[0] if "-R-" in image_of[t] else image_of[t][9:40] for t in g}
    print(f"  {g}: drawing numbers {sorted(nums)}")

# ---- hidden near-duplicates: same relative layout of boxes? ----
print("\nNEAR-DUPLICATE CHECK (share of boxes that have a box at almost the same relative position in the other drawing)")
sims = []
for a, b in combinations(sorted(boxes_of), 2):
    A, B = boxes_of[a], boxes_of[b]
    hit = sum(any(abs(x[1] - y[1]) < 0.01 and abs(x[2] - y[2]) < 0.01 for y in B) for x in A)
    hit2 = sum(any(abs(x[1] - y[1]) < 0.01 and abs(x[2] - y[2]) < 0.01 for y in A) for x in B)
    sims.append((min(hit / len(A), hit2 / len(B)), a, b))
for s, a, b in sorted(sims, reverse=True)[:10]:
    same = "same group" if group_of.get(a) and group_of.get(a) == group_of.get(b) else "NOT grouped"
    print(f"  tasks {a:2} & {b:2}: {s:.0%}  ({same})")

# ---- box quality ----
print("\nBOX QUALITY")
tiny, dups, overlaps = [], [], []
for t, B in boxes_of.items():
    W, H = rows[t - 1]["width"], rows[t - 1]["height"]
    tiny += [(t, round(x[3] * W), round(x[4] * H)) for x in B if x[3] * W < 20 or x[4] * H < 20]
    for x, y in combinations(B, 2):
        v = iou(x, y)
        if v > 0.7:
            dups.append((t, round(v, 2), x[0], y[0]))
        elif v > 0.1:
            overlaps.append((t, round(v, 2)))
print("  boxes smaller than 20 px:", tiny or "none")
print("  near-duplicate boxes (IoU>0.7):", dups or "none")
print("  partly overlapping boxes (IoU 0.1-0.7):", len(overlaps), overlaps[:10])

# ---- YOLO labels vs Label Studio JSON ----
print("\nYOLO vs LABEL STUDIO JSON")
ls = json.load(open(ROOT / "annotations_full.json"))
name_to_task = {Path(v).name: k for k, v in image_of.items()}
CLS = {"Control Valve": 4, "Instrument DCS": 15}
worst, mismatched_counts = 0, []
for task in ls:
    t = name_to_task[Path(task["data"]["image"]).name]
    res = [r for r in task["annotations"][0]["result"] if r["type"] == "rectanglelabels"]
    if len(res) != len(boxes_of[t]):
        mismatched_counts.append((t, len(res), len(boxes_of[t])))
    for r in res:
        v = r["value"]
        c = CLS[v["rectanglelabels"][0]]
        xc, yc = (v["x"] + v["width"] / 2) / 100, (v["y"] + v["height"] / 2) / 100
        d = min(abs(xc - b[1]) + abs(yc - b[2]) for b in boxes_of[t] if b[0] == c)
        worst = max(worst, d)
print("  tasks where box counts differ:", mismatched_counts or "none")
print(f"  largest centre difference between a JSON box and its nearest YOLO box: {worst:.6f} (fraction of image)")
