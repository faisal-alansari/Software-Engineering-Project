"""Steps 2.1 / 2.1b — build the training labels from the raw Label Studio export.

1. Remap class ids 4 -> 0 (Control Valve) and 15 -> 1 (Instrument DCS).
2. Split boxes that cover two stacked tags (config.MERGED_BOXES) at the gap between the frames.

The raw labels/ folder is never changed; the result is always rebuilt from it into
data/labels_2class/, so running this twice gives the same result.
"""

from collections import Counter

import numpy as np

from pid_kks import config
from pid_kks.dataset import label_path, open_drawing, read_label_rows, task_images, write_label_rows


def _split_merged_boxes(task: int, rows: list[list[str]], n: int) -> list[list[str]]:
    """Replace the `n` tallest boxes by two boxes each, split where the frame's side line breaks.

    Inside one tag the frame's left side line is continuous; between two stacked frames it
    is missing. So we look for rows without ink in a thin strip around the box's left edge.
    """
    image = np.asarray(open_drawing(task))
    H, W = image.shape
    tallest = sorted(range(len(rows)), key=lambda i: -float(rows[i][4]))[:n]
    new_rows = []
    for i in tallest:
        cls = rows[i][0]
        xc, yc, w, h = map(float, rows[i][1:])
        x0 = int((xc - w / 2) * W)
        y0, y1 = int((yc - h / 2) * H), int((yc + h / 2) * H)
        side_line = (image[y0:y1, max(0, x0 - 6) : x0 + 10] < config.INK_THRESHOLD).any(axis=1)
        gap = [r for r in range(len(side_line)) if not side_line[r] and 0.3 < r / len(side_line) < 0.7]
        if not gap:
            raise ValueError(f"task {task}: no gap found in box {i}")
        g0, g1 = y0 + gap[0], y0 + gap[-1]
        for a, b in ((y0, g0), (g1, y1)):
            new_rows.append([cls, f"{xc:.6f}", f"{(a + b) / 2 / H:.6f}", f"{w:.6f}", f"{(b - a) / H:.6f}"])
        print(f"task {task}: box {h * H:.0f}px tall split into {g0 - y0}px + {y1 - g1}px (gap {g1 - g0}px)")
    return [row for k, row in enumerate(rows) if k not in tallest] + new_rows


def build_training_labels() -> None:
    config.LABELS_DIR.mkdir(parents=True, exist_ok=True)
    before, after = Counter(), Counter()
    for task in sorted(task_images()):
        rows = read_label_rows(label_path(task))
        before.update(row[0] for row in rows)
        rows = [[config.CLASS_REMAP[row[0]], *row[1:]] for row in rows]
        if task in config.MERGED_BOXES:
            rows = _split_merged_boxes(task, rows, config.MERGED_BOXES[task])
        after.update(row[0] for row in rows)
        write_label_rows(label_path(task, config.LABELS_DIR), rows)
    config.CLASSES_FILE.write_text("".join(f"{name}\n" for name in config.CLASS_NAMES))
    print("raw class ids:", dict(before), "| training class ids:", dict(after))
