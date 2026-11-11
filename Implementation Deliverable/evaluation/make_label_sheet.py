"""Make a labelling sheet for an OPEN100 drawing.

For each drawing it writes, into evaluation/labels/open100/:
  <n>_numbered.png  - the drawing with every answer-key symbol boxed and numbered
  <n>_labels.csv    - one row per number; the owner fills in status, rule and note

These labels become the answer key for the Include/Exclude test.

Example (run from the "Implementation Deliverable" folder):
    uv run python -m evaluation.make_label_sheet --pages 5,0
"""

import argparse
import csv
from pathlib import Path

from evaluation.answer_key import load_answer_key
from pid_scope.config import load_settings, path_setting
from pid_scope.core.connections import draw_numbered_marks
from pid_scope.core.models import Item
from pid_scope.core.prepare_image import load_pages

LABELS_DIR = Path(__file__).parent / "labels" / "open100"
COLUMNS = ["number", "class", "x", "y", "status", "rule", "note"]


def make_sheet(page_number: str) -> Path:
    drawing = path_setting("public_pid_dir") / "PID2Graph OPEN100" / f"{page_number}.png"
    key = load_answer_key(drawing.with_suffix(".graphml"))
    # Number top-to-bottom, left-to-right, so neighbouring numbers are near each other on the drawing.
    symbols = sorted(key.symbols, key=lambda s: (round(s.box.ymin / 150), s.box.xmin))
    items = [Item(n, s.item_class, s.box) for n, s in enumerate(symbols, start=1)]

    LABELS_DIR.mkdir(parents=True, exist_ok=True)
    page = load_pages(drawing, load_settings().pdf_dpi)[0]
    draw_numbered_marks(page, items).save(LABELS_DIR / f"{page_number}_numbered.png")

    csv_path = LABELS_DIR / f"{page_number}_labels.csv"
    if csv_path.exists():
        raise FileExistsError(f"{csv_path.name} already exists; not overwriting your labels")
    with open(csv_path, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        for item, symbol in zip(items, symbols):
            centre_x = round((item.box.xmin + item.box.xmax) / 2)
            centre_y = round((item.box.ymin + item.box.ymax) / 2)
            writer.writerow([item.id, item.item_class, centre_x, centre_y, "", "", ""])
    # Keep the link from number to answer-key node, so labels can be matched to the graph later.
    with open(LABELS_DIR / f"{page_number}_numbers_to_nodes.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["number", "node_id"])
        for item, symbol in zip(items, symbols):
            writer.writerow([item.id, symbol.node_id])
    return csv_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pages", required=True, help="OPEN100 drawing numbers, e.g. 5,0")
    for page_number in parser.parse_args().pages.split(","):
        print(f"wrote {make_sheet(page_number.strip())}")


if __name__ == "__main__":
    main()
