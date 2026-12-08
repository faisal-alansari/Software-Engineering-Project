"""Simple class baseline: call every tag the most common class.

The rule is fixed on the validation labels and then applied to the test labels. It is
given every tag for free (perfect finding), so it only measures the class decision.
Needs no drawings or weights: it reads the labels saved in evaluation/results.

    uv run python -m evaluation.baseline_majority
"""

import json
from collections import Counter
from pathlib import Path

RESULTS = Path(__file__).parent / "results"
NAMES = {0: "Control Valve", 1: "Instrument DCS"}


def class_counts(split: str) -> Counter:
    drawings = json.loads((RESULTS / f"yolo_drawings_{split}.json").read_text())
    return Counter(label["cls"] for drawing in drawings for label in drawing["labels"])


def main() -> None:
    val, test = class_counts("val"), class_counts("test")
    majority = val.most_common(1)[0][0]
    print(f"validation labels: {sum(val.values())} tags, "
          + ", ".join(f"{NAMES[c]} {n}" for c, n in sorted(val.items())))
    print(f"rule chosen on validation: every tag is '{NAMES[majority]}'")
    right, total = test[majority], sum(test.values())
    print(f"test labels: {total} tags, " + ", ".join(f"{NAMES[c]} {n}" for c, n in sorted(test.items())))
    print(f"baseline on test: right class for {right} of {total} tags ({100 * right / total:.1f}%)")


if __name__ == "__main__":
    main()
