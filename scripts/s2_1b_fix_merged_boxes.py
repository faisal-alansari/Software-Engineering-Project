"""Step 2.1b — Fix boxes that cover TWO stacked tags (found in Step 2.3, task 8).

Each such box is split at the white gap between the two frames (found from the pixels:
the rows inside the box with almost no ink). Only data/labels_2class/ is changed; the
original labels/ stay as exported, so the fix can also be made in Label Studio later.
"""
from pathlib import Path
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
image_of = {int(l.split("\t")[0]): l.split("\t")[1] for l in (ROOT / "task_to_image.tsv").read_text().splitlines()[1:]}
FIX = {8: 2}            # task -> number of merged boxes expected (the two tallest boxes on the sheet)

for t, n in FIX.items():
    name = image_of[t]
    lab = ROOT / "data" / "labels_2class" / f"{Path(name).stem}.txt"
    lines = [l.split() for l in lab.read_text().splitlines() if l.strip()]
    if len(lines) != 89:
        print(f"task {t}: already fixed ({len(lines)} boxes), skipping"); continue
    im = np.asarray(Image.open(ROOT / "images" / name).convert("L"))
    H, W = im.shape
    tallest = sorted(range(len(lines)), key=lambda i: -float(lines[i][4]))[:n]
    new = []
    for i in tallest:
        c, xc, yc, w, h = lines[i][0], *map(float, lines[i][1:])
        x0 = int((xc - w / 2) * W)
        y0, y1 = int((yc - h / 2) * H), int((yc + h / 2) * H)
        # The frame's left side line is continuous inside a tag and missing in the gap between two frames.
        # Look in a strip around the box's left edge for rows without any ink.
        side = (im[y0:y1, max(0, x0 - 6):x0 + 10] < 128).any(axis=1)
        rows = np.arange(len(side))
        gap = [r for r in rows if not side[r] and len(side) * 0.3 < r < len(side) * 0.7]
        assert gap, f"no gap found in task {t} box {i}"
        g0, g1 = y0 + gap[0], y0 + gap[-1]
        for a, b in ((y0, g0), (g1, y1)):
            new.append([c, f"{xc:.6f}", f"{(a + b) / 2 / H:.6f}", f"{w:.6f}", f"{(b - a) / H:.6f}"])
        print(f"task {t}: box {h * H:.0f}px tall split into {g0 - y0}px + {y1 - g1}px (gap {g1 - g0}px)")
    lines = [l for k, l in enumerate(lines) if k not in tallest] + new
    lab.write_text("\n".join(" ".join(l) for l in lines) + "\n")
    print(f"task {t}: {len(lines)} boxes now")
