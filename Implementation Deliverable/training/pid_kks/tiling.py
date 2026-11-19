"""Steps 2.2 / 2.3 — rescale each drawing and cut it into overlapping tiles with YOLO labels.

Rules (see config.py):
- Rescale so the short side is TARGET_SHORT_SIDE px (never enlarge); convert to grayscale.
- Tiles of TILE_SIZE px with at least TILE_OVERLAP px overlap, so every tag is fully inside
  at least one tile.
- A tag cut by a tile edge is kept (box clipped) if at least KEEP_FRACTION of it is inside;
  otherwise the fragment is painted white, so the model never sees an unlabeled piece of a tag.
  A whitened fragment never erases a tag that is kept in the same tile.
- Tiles without tags and with almost no ink are skipped; other tiles without tags are kept
  as negative examples.
Tiles are stored per drawing (data/tiles/task_XX/), so the split can move whole drawings.
"""

import csv
import math

import numpy as np
from PIL import Image

from pid_kks import config
from pid_kks.dataset import open_drawing, read_boxes, task_images

PixelBox = tuple[int, float, float, float, float]  # (class, x0, y0, x1, y1) in pixels


def rescale_factor(width: int, height: int) -> float:
    return min(1.0, config.TARGET_SHORT_SIDE / min(width, height))


def tile_starts(length: int) -> list[int]:
    """Evenly spaced tile positions covering `length`, with at least TILE_OVERLAP overlap."""
    size, overlap = config.TILE_SIZE, config.TILE_OVERLAP
    n = math.ceil((length - size) / (size - overlap)) + 1
    return [round(i * (length - size) / (n - 1)) for i in range(n)] if n > 1 else [0]


def _cut_tile(
    image: np.ndarray, boxes: list[PixelBox], x0: int, y0: int, fully_inside: list[bool]
) -> tuple[np.ndarray, list[str], int, int]:
    """Return the tile pixels, its label lines, and how many boxes were clipped / whitened."""
    size = config.TILE_SIZE
    x1, y1 = x0 + size, y0 + size
    tile = image[y0:y1, x0:x1].copy()
    lines, kept, n_clipped, n_whitened = [], [], 0, 0
    for i, (cls, bx0, by0, bx1, by1) in enumerate(boxes):
        ix0, iy0, ix1, iy1 = max(bx0, x0), max(by0, y0), min(bx1, x1), min(by1, y1)
        if ix1 <= ix0 or iy1 <= iy0:
            continue
        visible = (ix1 - ix0) * (iy1 - iy0) / ((bx1 - bx0) * (by1 - by0))
        if visible > 0.999:
            fully_inside[i] = True
        if visible >= config.KEEP_FRACTION:
            n_clipped += visible <= 0.999
            kept.append((int(ix0 - x0), int(iy0 - y0), math.ceil(ix1 - x0), math.ceil(iy1 - y0)))
            lines.append(
                f"{cls} {((ix0 + ix1) / 2 - x0) / size:.6f} {((iy0 + iy1) / 2 - y0) / size:.6f} "
                f"{(ix1 - ix0) / size:.6f} {(iy1 - iy0) / size:.6f}"
            )
        else:
            tile[int(iy0 - y0) : math.ceil(iy1 - y0), int(ix0 - x0) : math.ceil(ix1 - x0)] = 255
            n_whitened += 1
    for a, b, c, d in kept:  # undo any whitening that touched a kept tag
        tile[b:d, a:c] = image[y0 + b : y0 + d, x0 + a : x0 + c]
    return tile, lines, n_clipped, n_whitened


def rescaled_drawing(task: int) -> tuple[np.ndarray, float]:
    """The drawing as the model sees it (grayscale, rescaled), and the scale factor used.
    Shared by training (tiling) and prediction, so both cut exactly the same pixels."""
    im = open_drawing(task)
    W0, H0 = im.size
    scale = rescale_factor(W0, H0)
    if scale < 1:
        im = im.resize((round(W0 * scale), round(H0 * scale)), Image.LANCZOS, reducing_gap=3.0)
    return np.asarray(im), scale


def tile_drawing(task: int) -> tuple[list[dict], list[str]]:
    """Tile one drawing. Returns its rows for the tile index and any problems found."""
    image, scale = rescaled_drawing(task)
    H, W = image.shape

    boxes = [
        (c, xc * W - w * W / 2, yc * H - h * H / 2, xc * W + w * W / 2, yc * H + h * H / 2)
        for c, xc, yc, w, h in read_boxes(task, config.LABELS_DIR)
    ]
    problems = []
    max_tag = max(max(b[3] - b[1], b[4] - b[2]) for b in boxes)
    if max_tag > config.TILE_OVERLAP:
        problems.append(f"task {task}: biggest tag {max_tag:.0f}px > overlap {config.TILE_OVERLAP}px")

    out = config.TILES_DIR / f"task_{task:02d}"
    (out / "images").mkdir(parents=True, exist_ok=True)
    (out / "labels").mkdir(parents=True, exist_ok=True)
    fully_inside = [False] * len(boxes)
    index = []
    for r, y0 in enumerate(tile_starts(H)):
        for c, x0 in enumerate(tile_starts(W)):
            tile, lines, n_clipped, n_whitened = _cut_tile(image, boxes, x0, y0, fully_inside)
            ink = (tile < config.INK_THRESHOLD).mean()
            row = dict(task=task, tile="", x0=x0, y0=y0, boxes=len(lines), clipped=n_clipped,
                       whitened=n_whitened, ink=round(ink, 4), kept=0)  # fmt: skip
            if lines or ink >= config.MIN_INK:
                row["tile"], row["kept"] = f"task{task:02d}_r{r:02d}_c{c:02d}", 1
                Image.fromarray(tile).save(out / "images" / f"{row['tile']}.png", optimize=False, compress_level=6)
                (out / "labels" / f"{row['tile']}.txt").write_text("".join(f"{line}\n" for line in lines))
            index.append(row)

    missing = fully_inside.count(False)
    if missing:
        problems.append(f"task {task}: {missing} tags are not fully inside any tile")
    kept = [x for x in index if x["kept"]]
    print(
        f"task {task:2}: scale {scale:.3f} -> {W}x{H} | max tag {max_tag:4.0f}px | tiles kept {len(kept):3} "
        f"(with tags {sum(x['boxes'] > 0 for x in kept):3}) | fully-covered tags {len(boxes) - missing}/{len(boxes)}"
    )
    return index, problems


def tile_all() -> None:
    index, problems = [], []
    for task in sorted(task_images()):
        rows, found = tile_drawing(task)
        index += rows
        problems += found
    with open(config.TILES_INDEX_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=index[0].keys())
        writer.writeheader()
        writer.writerows(index)

    kept = [x for x in index if x["kept"]]
    print(
        f"\nTOTAL tiles kept: {len(kept)} | with tags: {sum(x['boxes'] > 0 for x in kept)} | "
        f"empty (negatives): {sum(x['boxes'] == 0 for x in kept)} | blank skipped: {len(index) - len(kept)}"
    )
    print(
        f"box instances in tiles: {sum(x['boxes'] for x in kept)} | clipped: {sum(x['clipped'] for x in kept)} | "
        f"fragments whitened: {sum(x['whitened'] for x in index)}"
    )
    print("PROBLEMS:", problems or "none")
