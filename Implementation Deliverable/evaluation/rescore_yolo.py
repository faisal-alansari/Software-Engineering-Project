"""Re-score the saved whole-drawing predictions of the final YOLO model, without running it.

The test set was used once (18 Nov 2026, `drawings --split test --final` in training/). Its
predictions were saved; this script recomputes the same numbers from them with the training
code's own matching and AP functions, so the result can be checked without touching the model.

    uv run python -m evaluation.rescore_yolo                 # val and test
    uv run python -m evaluation.rescore_yolo --split test
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

PROJECT_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = PROJECT_DIR / "evaluation" / "results"
sys.path.insert(0, str(PROJECT_DIR / "training"))
from pid_kks import config  # noqa: E402
from pid_kks.evaluate import match_tile  # noqa: E402
from pid_kks.predict import _average_precision  # noqa: E402


def rescore(split: str) -> None:
    drawings = json.loads((RESULTS_DIR / f"yolo_drawings_{split}.json").read_text())
    conf = config.FINAL_CONF
    print(f"{split}: {len(drawings)} whole drawings | saved predictions of model 'fixed' | threshold {conf}\n")
    print("task | tags | correct | mix-ups | false alarms | missed")
    total = np.zeros(5, dtype=int)
    for d in drawings:
        r = match_tile(d, conf)
        row = np.array([len(d["labels"]), len(r["tp"]), len(r["mixup"]), len(r["fp"]), len(r["fn"])])
        total += row
        print(f"{d['task']:4} | {row[0]:4} | {row[1]:7} | {row[2]:7} | {row[3]:12} | {row[4]:6}")
    n, tp, mix, fp, fn = total
    print(f"all  | {n:4} | {tp:7} | {mix:7} | {fp:12} | {fn:6}")
    print(f"\nprecision {tp / max(tp + mix + fp, 1):.4f} | recall {tp / n:.4f}  (a match needs the right class)")
    found = tp + mix
    print(f"any class: found {found / n:.1%} of tags | {found / max(found + fp, 1):.1%} of boxes are tags | "
          f"correct class {tp / max(found, 1):.1%} of found tags")

    tiers = {int(r["task"]): r["tier"] for r in csv.DictReader(open(config.DRAWINGS_CSV))}
    print("\nper tier | drawings | tags | correct | mix-ups | false alarms | missed")
    for tier in ("high", "medium", "low"):
        rows = [match_tile(d, conf) for d in drawings if tiers[d["task"]] == tier]
        tags = sum(len(d["labels"]) for d in drawings if tiers[d["task"]] == tier)
        if rows:
            k = [sum(len(r[x]) for r in rows) for x in ("tp", "mixup", "fp", "fn")]
            print(f"{tier:8} | {len(rows):8} | {tags:4} | {k[0]:7} | {k[1]:7} | {k[2]:12} | {k[3]:6}")
    maps = []
    for c, name in enumerate(config.CLASS_NAMES):
        aps = [_average_precision(drawings, c, t) for t in np.arange(0.5, 0.96, 0.05)]
        maps.append(aps)
        print(f"{name:15} AP50 {aps[0]:.4f} | AP50-95 {np.mean(aps):.4f}")
    print(f"{'all':15} mAP50 {np.mean([m[0] for m in maps]):.4f} | mAP50-95 {np.mean(maps):.4f}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", choices=("val", "test"), nargs="*", default=["val", "test"])
    for split in parser.parse_args().split:
        rescore(split)


if __name__ == "__main__":
    main()
