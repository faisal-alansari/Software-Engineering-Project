"""Shape test: two ways to tell the valve kind and instrument bubble type.

Option C (tag table): read the tag prefix and look it up in
    config/tag_prefixes.csv (e.g. KL -> check_z).
Option D (shape matching): cut the symbol out of the drawing and compare it
    with reference pictures of each shape (evaluation/shape_test/templates.csv
    points at answer-key symbols on drawings 9 and 66). The best match wins.
    Each reference is tried in 8 directions (4 turns, mirrored or not),
    because the same symbol is drawn horizontally, vertically or flipped.
    Both pictures are squeezed to SIZE x SIZE and compared once.

Boxes come either from the answer key (--boxes key) or from the saved Gemini
answers of a reading run (--boxes gemini). Tags always come from the saved
Gemini answers, matched to the answer-key symbol by box overlap.

Usage:
    uv run python -m evaluation.run_shape_test --drawings 91 --run 20261111-214859_gemini38_flash_synthetic
"""

import argparse
import csv
import json
import re
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from evaluation.answer_key import load_answer_key
from pid_scope.config import load_tag_prefixes
from pid_scope.core.models import Box

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "Public P&ID" / "Dataset PID"
SHAPE_DIR = ROOT / "evaluation" / "shape_test"
RESULTS = ROOT / "evaluation" / "results"
SIZE = 48  # every symbol picture is resized to SIZE x SIZE before comparing
BLUR = 1.0  # blur radius in pixels (after resizing), so small shifts do not matter
CLASSES = ("valve", "instrumentation")


def load_prefix_table() -> dict[str, tuple[str, str]]:
    # RO is a plain-circle bubble; the shape test compares bubble shapes only.
    return {prefix: (cls, "plain_circle" if kind == "restriction_orifice" else kind)
            for prefix, (cls, kind) in load_tag_prefixes().items()}


def shape_from_tag(tag: str, table: dict[str, tuple[str, str]]) -> str:
    """Option C: the first letter group in the tag that is a known prefix.

    Searching all letter groups handles tags such as "175 LG-10 917",
    where the prefix is not at the start.
    """
    for letters in re.findall(r"[A-Z]+", tag.upper()):
        if letters in table:
            return table[letters][1]
    return ""


def symbol_picture(page: Image.Image, box: Box) -> np.ndarray:
    """Cut out the symbol, slightly blurred so small shifts do not matter."""
    crop = page.crop((int(box.xmin), int(box.ymin), int(box.xmax), int(box.ymax)))
    return _normalise(crop)


def _normalise(crop: Image.Image) -> np.ndarray:
    small = crop.resize((SIZE, SIZE), Image.BILINEAR).filter(ImageFilter.GaussianBlur(BLUR))
    ink = 255.0 - np.asarray(small, dtype=float)  # ink is bright, paper is dark
    ink -= ink.mean()
    norm = np.linalg.norm(ink)
    return ink / norm if norm else ink


def load_templates() -> list[tuple[str, str, np.ndarray]]:
    """[(item_class, shape, picture)] with 8 directions for every reference."""
    pages, keys, templates = {}, {}, []
    with open(SHAPE_DIR / "templates.csv") as f:
        for row in csv.DictReader(f):
            dwg = row["drawing"]
            if dwg not in pages:
                pages[dwg] = Image.open(DATASET / f"{dwg}.png").convert("L")
                keys[dwg] = {s.node_id: s for s in load_answer_key(DATASET / f"{dwg}.graphml").symbols}
            symbol = keys[dwg][row["node_id"]]
            b = symbol.box
            crop = pages[dwg].crop((int(b.xmin), int(b.ymin), int(b.xmax), int(b.ymax)))
            for mirrored in (False, True):
                base = crop.transpose(Image.FLIP_LEFT_RIGHT) if mirrored else crop
                for turns in range(4):
                    turned = base.rotate(90 * turns, expand=True, fillcolor=255)
                    templates.append((symbol.item_class, row["shape"], _normalise(turned)))
    return templates


def shape_from_picture(picture: np.ndarray, item_class: str, templates) -> tuple[str, float]:
    """Option D: the reference shape with the highest similarity (1.0 = identical)."""
    best_shape, best_score = "", -1.0
    for t_class, shape, t_picture in templates:
        if t_class != item_class:
            continue
        score = float((picture * t_picture).sum())
        if score > best_score:
            best_shape, best_score = shape, score
    return best_shape, best_score


def run(drawing: str, run_dir: Path, boxes: str, table, templates) -> list[dict]:
    key = load_answer_key(DATASET / f"{drawing}.graphml")
    page = Image.open(DATASET / f"{drawing}.png").convert("L")
    found = json.loads((run_dir / f"{drawing}.json").read_text())["items"]
    found_boxes = [Box(**item["box"]) for item in found]

    rows = []
    for symbol in key.symbols:
        if symbol.item_class not in CLASSES:
            continue
        overlaps = [symbol.box.iou(b) for b in found_boxes]
        best = int(np.argmax(overlaps)) if overlaps else -1
        matched = best >= 0 and overlaps[best] >= 0.5
        if boxes == "gemini" and not matched:
            continue  # Gemini missed this symbol, so there is no box to test
        box = found_boxes[best] if boxes == "gemini" else symbol.box
        tag = found[best]["tag"] if matched else ""
        shape_d, score = shape_from_picture(symbol_picture(page, box), symbol.item_class, templates)
        rows.append({
            "drawing": drawing, "node_id": symbol.node_id, "item_class": symbol.item_class,
            "xmin": round(box.xmin), "ymin": round(box.ymin), "xmax": round(box.xmax), "ymax": round(box.ymax),
            "tag": tag, "shape_c": shape_from_tag(tag, table), "shape_d": shape_d, "score_d": round(score, 3),
        })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--drawings", nargs="+", required=True)
    parser.add_argument("--run", required=True, help="folder in evaluation/results with saved Gemini answers")
    parser.add_argument("--boxes", choices=("key", "gemini"), default="key")
    parser.add_argument("--size", type=int, default=SIZE)
    parser.add_argument("--blur", type=float, default=BLUR)
    args = parser.parse_args()
    globals().update(SIZE=args.size, BLUR=args.blur)

    table, templates = load_prefix_table(), load_templates()
    rows = []
    for drawing in args.drawings:
        rows += run(drawing, RESULTS / args.run, args.boxes, table, templates)

    out = RESULTS / f"{datetime.now():%Y%m%d-%H%M%S}_shape_test_{args.boxes}_boxes"
    out.mkdir(parents=True)
    with open(out / "shapes.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    agree = sum(r["shape_c"] == r["shape_d"] for r in rows)
    no_tag = sum(not r["shape_c"] for r in rows)
    print(f"{len(rows)} symbols; C and D agree on {agree} ({agree / len(rows):.0%}); C has no known prefix on {no_tag}")
    print(f"saved: {out / 'shapes.csv'}")


if __name__ == "__main__":
    main()
