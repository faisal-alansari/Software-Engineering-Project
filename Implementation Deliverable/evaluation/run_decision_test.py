"""Decision test: how good are the Include / Exclude / Review results?

The true status of every answer-key symbol comes from its true kind
(evaluation/labels/synthetic/<drawing>_kinds.csv, confirmed by the owner)
put through the same criteria tables as the code. So this test measures the
whole chain on real model output: symbols missed, wrong class, wrong or
missing tag. A detection that matches no answer-key symbol is not equipment,
so its true status is Exclude.

Outcomes follow the architecture report (G.4.2): correct Include, correct
Exclude, false Include, false Exclude, Review (true status was not Review),
correct Review, missed, and decided_a_review_item (the criteria say Review,
but the system gave Include or Exclude).

No model is called: it uses the saved answers of a reading run.

Usage:
    uv run python -m evaluation.run_decision_test --drawings 91 --run 20261111-214859_gemini38_flash_synthetic
"""

import argparse
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw

from evaluation.answer_key import load_answer_key
from evaluation.metrics import match_items
from pid_scope.config import load_tag_prefixes
from pid_scope.core.criteria_rules import (EXCLUDE, GENERAL_TAGGED, INCLUDE, INSTRUMENT_RULES, OTHER_VALVE,
                                           REVIEW, VALVE_RULES, decide_all)
from pid_scope.core.models import Box, Item
from pid_scope.core.remove_duplicates import remove_duplicates
from pid_scope.config import load_settings

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "Public P&ID" / "Dataset PID"
LABELS = ROOT / "evaluation" / "labels" / "synthetic"
RESULTS = ROOT / "evaluation" / "results"
COLOURS = {INCLUDE: (0, 160, 0), EXCLUDE: (150, 150, 150), REVIEW: (230, 140, 0)}


def true_status(item_class: str, kind: str) -> str:
    """The status the criteria give to a symbol of this true class and kind."""
    if kind == "unknown":
        return "Unknown"  # missed by the model and not yet named by the owner
    if item_class == "valve":
        return VALVE_RULES.get(kind, OTHER_VALVE)[0]
    if item_class == "instrumentation":
        return INSTRUMENT_RULES[kind][0]
    if item_class == "general":
        return EXCLUDE if kind == "fitting" else GENERAL_TAGGED[kind][0]
    raise ValueError(f"no true status for {item_class}/{kind}")


def load_labels(drawing: str) -> dict[str, tuple[str, str]]:
    with open(LABELS / f"{drawing}_kinds.csv", encoding="utf-8") as file:
        lines = [line for line in file if not line.startswith("#")]
    return {row["node_id"]: (row["item_class"], row["kind"]) for row in csv.DictReader(lines)}


def outcome(truth: str, predicted: str | None) -> str:
    if predicted is None:
        return "missed"
    if truth == predicted:
        return {INCLUDE: "correct_include", EXCLUDE: "correct_exclude", REVIEW: "correct_review"}[truth]
    if predicted == REVIEW:
        return "review"
    if truth == INCLUDE:
        return "false_exclude"
    if truth == EXCLUDE:
        return "false_include"
    return "decided_a_review_item"  # the criteria say Review, but the system decided


def run(drawing: str, run_dir: Path, prefixes, out: Path) -> list[dict]:
    key = load_answer_key(DATASET / f"{drawing}.graphml")
    labels = load_labels(drawing)
    saved = json.loads((run_dir / f"{drawing}.json").read_text())["items"]
    items = [Item(i["id"], i["item_class"], Box(**i["box"]), i["tag"]) for i in saved]
    # The same steps as pipeline.process_page() after reading.
    items = remove_duplicates(items, prefixes, load_settings().merge_iou)
    decisions = decide_all(items, prefixes)
    matches = match_items(items, key)  # found item id -> answer-key node id
    found_for_node = {node: item_id for item_id, node in matches.items()}
    by_id = {item.id: item for item in items}

    rows = []
    for symbol in key.symbols:
        true_class, kind = labels[symbol.node_id]
        truth = true_status(true_class, kind)
        item_id = found_for_node.get(symbol.node_id)
        decision = decisions.get(item_id)
        rows.append({"drawing": drawing, "node_id": symbol.node_id, "true_class": true_class, "true_kind": kind,
                     "true_status": truth, "found_class": by_id[item_id].item_class if item_id else "",
                     "tag": by_id[item_id].tag if item_id else "",
                     "status": decision.status if decision else "", "rules": " ".join(decision.rule_ids) if decision else "",
                     "outcome": outcome(truth, decision.status if decision else None)})
    for item in items:
        if item.id not in matches:  # a detection that is no real symbol
            decision = decisions[item.id]
            rows.append({"drawing": drawing, "node_id": "", "true_class": "none", "true_kind": "", "true_status": EXCLUDE,
                         "found_class": item.item_class, "tag": item.tag, "status": decision.status,
                         "rules": " ".join(decision.rule_ids), "outcome": outcome(EXCLUDE, decision.status)})

    # Picture of the decisions: green Include, grey Exclude, orange Review.
    page = Image.open(DATASET / f"{drawing}.png").convert("RGB")
    draw = ImageDraw.Draw(page)
    for item in items:
        b = item.box
        draw.rectangle((b.xmin - 6, b.ymin - 6, b.xmax + 6, b.ymax + 6), outline=COLOURS[decisions[item.id].status], width=8)
    page.save(out / f"{drawing}_decisions.png")
    return rows


def summarise(rows: list[dict]) -> dict[str, float]:
    counts = Counter(row["outcome"] for row in rows)
    n = len(rows)
    real_include = sum(row["true_status"] == INCLUDE for row in rows)
    return {
        "items": n,
        "correctly_assisted": (counts["correct_include"] + counts["correct_exclude"]) / n,
        "correct_incl_review": (counts["correct_include"] + counts["correct_exclude"] + counts["correct_review"]) / n,
        "correct_include_of_real_include": counts["correct_include"] / real_include if real_include else 0.0,
        "false_exclude": counts["false_exclude"] / n,
        "false_include": counts["false_include"] / n,
        "review": (counts["review"] + counts["correct_review"]) / n,
        "missed": counts["missed"] / n,
        **{f"count_{name}": counts[name] for name in sorted(counts)},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--drawings", nargs="+", required=True)
    parser.add_argument("--run", required=True, help="folder in evaluation/results with saved Gemini answers")
    args = parser.parse_args()

    out = RESULTS / f"{datetime.now():%Y%m%d-%H%M%S}_decision_test_{'-'.join(args.drawings)}"
    out.mkdir(parents=True)
    prefixes = load_tag_prefixes()
    rows = [row for drawing in args.drawings for row in run(drawing, RESULTS / args.run, prefixes, out)]
    with open(out / "decisions.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for name, value in summarise(rows).items():
        print(f"{name:34} {value:.1%}" if isinstance(value, float) else f"{name:34} {value}")
    print(f"saved: {out}")


if __name__ == "__main__":
    main()
