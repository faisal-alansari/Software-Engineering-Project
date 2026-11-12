"""Draft the true kind of every answer-key symbol, for the owner to confirm.

The answer key only says valve / instrumentation / general. The decision test
also needs the kind inside the class (check valve, bubble type, fitting...).
This script drafts it from the tag Gemini read on the matched symbol, using
config/tag_prefixes.csv, and draws a numbered check sheet grouped by kind.
The owner looks at every group and names any picture that is in the wrong
group; the labels file is then corrected and becomes the truth.

Symbols that Gemini missed get kind "unknown" and their own group on the sheet.

Usage:
    uv run python -m evaluation.draft_kind_labels --drawings 111 412 --run <reading run folder>
"""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from evaluation.answer_key import load_answer_key
from evaluation.metrics import match_items
from pid_scope.config import load_tag_prefixes
from pid_scope.core.criteria_rules import tag_prefix
from pid_scope.core.models import Box, Item

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "Public P&ID" / "Dataset PID"
LABELS = ROOT / "evaluation" / "labels" / "synthetic"
RESULTS = ROOT / "evaluation" / "results"
CELL, COLS = 150, 10


def draft(drawing: str, run_dir: Path, prefixes) -> list[dict]:
    key = load_answer_key(DATASET / f"{drawing}.graphml")
    saved = json.loads((run_dir / f"{drawing}.json").read_text())["items"]
    items = [Item(i["id"], i["item_class"], Box(**i["box"]), i["tag"]) for i in saved]
    found_for_node = {node: item_id for item_id, node in match_items(items, key).items()}
    tags = {item.id: item.tag for item in items}

    rows = []
    for symbol in key.symbols:
        item_id = found_for_node.get(symbol.node_id)
        tag = tags[item_id] if item_id else ""
        prefix = tag_prefix(tag, prefixes)
        if item_id is None:
            kind = "unknown"  # Gemini missed it: the owner names the kind from the picture
        elif symbol.item_class == "general":
            # Only tagged OP-/CS- items are not plain fittings.
            kind = prefixes[prefix][1] if prefix and prefixes[prefix][0] == "general" else "fitting"
        elif prefix and prefixes[prefix][0] == symbol.item_class:
            kind = prefixes[prefix][1]
        else:
            kind = "unknown"  # no usable tag: the owner names the kind from the picture
        rows.append({"node_id": symbol.node_id, "item_class": symbol.item_class, "kind": kind,
                     "tag": tag, "box": symbol.box})
    return rows


def save_labels(drawing: str, rows: list[dict]) -> Path:
    path = LABELS / f"{drawing}_kinds.csv"
    with open(path, "w", encoding="utf-8") as file:
        file.write(f"# True kind of every answer-key symbol on drawing {drawing}. Drafted from the tag table;\n"
                   "# to be confirmed by the owner on the check sheet.\nnode_id,item_class,kind\n")
        for row in rows:
            file.write(f"{row['node_id']},{row['item_class']},{row['kind']}\n")
    return path


def save_sheet(drawing: str, rows: list[dict], out: Path) -> Path:
    page = Image.open(DATASET / f"{drawing}.png").convert("RGB")
    groups: dict[str, list[tuple[int, dict]]] = {}
    for number, row in enumerate(rows, start=1):
        groups.setdefault(f"{row['item_class']} / {row['kind']}", []).append((number, row))
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
    title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    height = sum(36 + ((len(g) + COLS - 1) // COLS) * (CELL + 22) for g in groups.values())
    sheet = Image.new("RGB", (COLS * CELL, height), "white")
    draw = ImageDraw.Draw(sheet)
    y = 0
    for name in sorted(groups):
        members = groups[name]
        draw.text((6, y + 8), f"{name}  ({len(members)})", fill="red" if "unknown" in name else "black", font=title_font)
        y += 36
        for k, (number, row) in enumerate(members):
            b, pad = row["box"], 25
            crop = page.crop((int(b.xmin) - pad, int(b.ymin) - pad, int(b.xmax) + pad, int(b.ymax) + pad))
            crop.thumbnail((CELL - 10, CELL - 10))
            x, cy = (k % COLS) * CELL, y + (k // COLS) * (CELL + 22)
            sheet.paste(crop, (x + 5, cy))
            draw.text((x + 5, cy + CELL - 6), f"#{number}  {row['tag'][:14]}", fill="black", font=font)
        y += ((len(members) + COLS - 1) // COLS) * (CELL + 22)
    path = out / f"{drawing}_check_sheet.png"
    sheet.save(path)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--drawings", nargs="+", required=True)
    parser.add_argument("--run", required=True, help="folder in evaluation/results with saved Gemini answers")
    args = parser.parse_args()
    prefixes = load_tag_prefixes()
    for drawing in args.drawings:
        rows = draft(drawing, RESULTS / args.run, prefixes)
        unknown = sum(row["kind"] == "unknown" for row in rows)
        print(f"{drawing}: {len(rows)} symbols, {unknown} unknown")
        print("  labels:", save_labels(drawing, rows))
        print("  sheet: ", save_sheet(drawing, rows, RESULTS / args.run))


if __name__ == "__main__":
    main()
