"""Step 2.3 — Rescale every drawing and cut it into overlapping tiles (with YOLO labels per tile).

Rules (decided in Step 2.2 / 2.3):
- Rescale: short side -> 3508 px, never upscale. Convert to grayscale (mixed L/RGB input; drawings are black & white).
- Tiles: 1024 x 1024, neighbouring tiles overlap by at least OVERLAP px (larger than the biggest tag),
  so every tag is completely inside at least one tile.
- A tag cut by a tile edge: if >= KEEP_FRAC of its area is inside the tile, keep it (box clipped to the tile);
  otherwise paint that fragment white, so the model never sees an unlabeled piece of a tag.
  A whitened fragment never erases a tag that IS kept in the same tile (kept boxes are painted back).
- Tiles with almost no ink (blank paper) are skipped.
Tiles are stored per drawing (data/tiles/task_XX/...), so the split in Stage 3 can move whole drawings.
"""
import csv
import math
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "data" / "labels_2class"
OUT = ROOT / "data" / "tiles"
TILE, OVERLAP, KEEP_FRAC, TARGET_SHORT = 1024, 256, 0.6, 3508
MIN_INK = 0.002                      # tiles with less than 0.2% dark pixels count as blank

image_of = {int(l.split("\t")[0]): l.split("\t")[1] for l in (ROOT / "task_to_image.tsv").read_text().splitlines()[1:]}


def starts(length):
    n = math.ceil((length - TILE) / (TILE - OVERLAP)) + 1
    return [round(i * (length - TILE) / (n - 1)) for i in range(n)] if n > 1 else [0]


index, problems = [], []
for t, name in sorted(image_of.items()):
    im = Image.open(ROOT / "images" / name).convert("L")
    W0, H0 = im.size
    s = min(1.0, TARGET_SHORT / min(W0, H0))
    if s < 1:
        im = im.resize((round(W0 * s), round(H0 * s)), Image.LANCZOS, reducing_gap=3.0)
    W, H = im.size
    arr = np.asarray(im)

    boxes = []                                                      # pixel coords in the rescaled image
    for l in (LABELS / f"{Path(name).stem}.txt").read_text().splitlines():
        c, xc, yc, w, h = l.split()
        xc, yc, w, h = float(xc) * W, float(yc) * H, float(w) * W, float(h) * H
        boxes.append((int(c), xc - w / 2, yc - h / 2, xc + w / 2, yc + h / 2))
    max_tag = max(max(b[3] - b[1], b[4] - b[2]) for b in boxes)
    if max_tag > OVERLAP:
        problems.append(f"task {t}: biggest tag {max_tag:.0f}px > overlap {OVERLAP}px")

    d = OUT / f"task_{t:02d}"
    (d / "images").mkdir(parents=True, exist_ok=True)
    (d / "labels").mkdir(parents=True, exist_ok=True)
    fully_inside = [False] * len(boxes)
    for r, y0 in enumerate(starts(H)):
        for cidx, x0 in enumerate(starts(W)):
            x1, y1 = x0 + TILE, y0 + TILE
            tile = arr[y0:y1, x0:x1].copy()
            lines, n_clip, n_white, kept_boxes = [], 0, 0, []
            for i, (c, bx0, by0, bx1, by1) in enumerate(boxes):
                ix0, iy0, ix1, iy1 = max(bx0, x0), max(by0, y0), min(bx1, x1), min(by1, y1)
                if ix1 <= ix0 or iy1 <= iy0:
                    continue
                frac = (ix1 - ix0) * (iy1 - iy0) / ((bx1 - bx0) * (by1 - by0))
                if frac > 0.999:
                    fully_inside[i] = True
                if frac >= KEEP_FRAC:
                    n_clip += frac <= 0.999
                    kept_boxes.append((int(ix0 - x0), int(iy0 - y0), math.ceil(ix1 - x0), math.ceil(iy1 - y0)))
                    lines.append(f"{c} {((ix0 + ix1) / 2 - x0) / TILE:.6f} {((iy0 + iy1) / 2 - y0) / TILE:.6f} "
                                 f"{(ix1 - ix0) / TILE:.6f} {(iy1 - iy0) / TILE:.6f}")
                else:
                    tile[int(iy0 - y0):math.ceil(iy1 - y0), int(ix0 - x0):math.ceil(ix1 - x0)] = 255
                    n_white += 1
            # whitening must never erase a tag we keep: paint kept boxes back from the original
            for a, b, c2, d2 in kept_boxes:
                tile[b:d2, a:c2] = arr[y0 + b:y0 + d2, x0 + a:x0 + c2]
            ink = (tile < 128).mean()
            if not lines and ink < MIN_INK:
                index.append(dict(task=t, tile="", x0=x0, y0=y0, boxes=0, clipped=0, whitened=n_white, ink=round(ink, 4), kept=0))
                continue
            stem = f"task{t:02d}_r{r:02d}_c{cidx:02d}"
            Image.fromarray(tile).save(d / "images" / f"{stem}.png", optimize=False, compress_level=6)
            (d / "labels" / f"{stem}.txt").write_text("\n".join(lines) + ("\n" if lines else ""))
            index.append(dict(task=t, tile=stem, x0=x0, y0=y0, boxes=len(lines), clipped=n_clip, whitened=n_white, ink=round(ink, 4), kept=1))
    missing = fully_inside.count(False)
    if missing:
        problems.append(f"task {t}: {missing} tags are not fully inside any tile")
    kept = [x for x in index if x["task"] == t and x["kept"]]
    print(f"task {t:2}: scale {s:.3f} -> {W}x{H} | max tag {max_tag:4.0f}px | tiles kept {len(kept):3} "
          f"(with tags {sum(x['boxes'] > 0 for x in kept):3}) | fully-covered tags {len(boxes) - missing}/{len(boxes)}")

with open(ROOT / "data" / "tiles_index.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=index[0].keys())
    w.writeheader()
    w.writerows(index)

kept = [x for x in index if x["kept"]]
print("\nTOTAL tiles kept:", len(kept), "| with tags:", sum(x["boxes"] > 0 for x in kept),
      "| empty (negatives):", sum(x["boxes"] == 0 for x in kept), "| blank skipped:", sum(not x["kept"] for x in index))
print("box instances in tiles:", sum(x["boxes"] for x in kept), "| clipped:", sum(x["clipped"] for x in kept),
      "| fragments whitened:", sum(x["whitened"] for x in index))
print("PROBLEMS:", problems or "none")
