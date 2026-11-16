"""Step 2.2 — Choose a rescaling rule so tags come out at a more similar pixel size on every sheet.

The rule must work on NEW drawings too, where we have no labels. So it may only use things we
know without labels: the image size (DPI metadata turned out unreliable, e.g. task 3 says 96 dpi).
We compare the spread of tag sizes for a few candidate rules.
"""
import csv
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "data" / "drawings.csv")))

RULES = {
    "no rescale": lambda r: 1.0,
    "short side -> 3508 px (A3 @300dpi), never upscale": lambda r: min(1.0, 3508 / int(r["short_side"])),
    "long side  -> 4961 px, never upscale": lambda r: min(1.0, 4961 / max(int(r["width"]), int(r["height"]))),
}
for name, rule in RULES.items():
    sizes = sorted((int(r["tag_h_px"]) * rule(r), int(r["task"])) for r in rows)
    ratio = sizes[-1][0] / sizes[0][0]
    print(f"{name:52} median tag height per sheet: min {sizes[0][0]:5.0f} (task {sizes[0][1]}) | "
          f"median {median(s for s, _ in sizes):5.0f} | max {sizes[-1][0]:5.0f} (task {sizes[-1][1]}) | max/min {ratio:.1f}x")
