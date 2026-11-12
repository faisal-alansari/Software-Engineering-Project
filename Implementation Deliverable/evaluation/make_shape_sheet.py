"""Picture sheet for checking the shape test by hand.

Symbols are grouped by the tag-table answer (option C). Under each picture:
the number to refer to, then C's and D's answer. Red text = C and D disagree.
The owner checks that every picture belongs to its group and says which answer
is right for the red ones.

Usage:
    uv run python -m evaluation.make_shape_sheet evaluation/results/<shape test>/shapes.csv
"""

import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "Public P&ID" / "Dataset PID"
CELL, COLS = 150, 10


def main(csv_path: Path) -> None:
    rows = list(csv.DictReader(open(csv_path)))
    for number, row in enumerate(rows, start=1):
        row["number"] = number
    groups: dict[str, list[dict]] = {}
    for row in sorted(rows, key=lambda r: (r["item_class"], r["shape_c"])):
        groups.setdefault(row["shape_c"] or "(no prefix)", []).append(row)

    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
    title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    height = sum(36 + ((len(g) + COLS - 1) // COLS) * (CELL + 40) for g in groups.values())
    sheet = Image.new("RGB", (COLS * CELL, height), "white")
    draw = ImageDraw.Draw(sheet)
    pages: dict[str, Image.Image] = {}
    y = 0
    for shape, members in groups.items():
        draw.text((6, y + 8), f"{shape}  ({len(members)})", fill="black", font=title_font)
        y += 36
        for k, row in enumerate(members):
            page = pages.setdefault(row["drawing"], Image.open(DATASET / f"{row['drawing']}.png").convert("RGB"))
            pad = 25
            crop = page.crop((int(row["xmin"]) - pad, int(row["ymin"]) - pad, int(row["xmax"]) + pad, int(row["ymax"]) + pad))
            crop.thumbnail((CELL - 10, CELL - 10))
            x, cy = (k % COLS) * CELL, y + (k // COLS) * (CELL + 40)
            sheet.paste(crop, (x + 5, cy))
            agree = row["shape_c"] == row["shape_d"]
            colour = "black" if agree else "red"
            draw.text((x + 5, cy + CELL - 6), f"#{row['number']}  {row['tag'][:14]}", fill=colour, font=font)
            draw.text((x + 5, cy + CELL + 12), "C=D" if agree else f"D: {row['shape_d']}", fill=colour, font=font)
        y += ((len(members) + COLS - 1) // COLS) * (CELL + 40)
    out = csv_path.with_name("check_sheet.png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
