"""How well the system reads the KKS code inside the tags it finds (validation drawings only).

Runs the real core (detector + OCR) on the 8 validation drawings and counts:
- tags read as a complete KKS code (system + equipment),
- tags whose code disagrees with the detector's class (a valve tag must have an `AA` code):
  each one is either an OCR misread or a class error, and is listed for a check by eye.
There is no typed answer key for the KKS text, so correctness was also checked by eye on a
random sample (`--sheet` draws one). The test drawings are not used.

Needs the company drawings (training/images) and the model file; both are not in git.

    uv run python -m evaluation.ocr_check
    uv run python -m evaluation.ocr_check --sheet ocr_sample.png
"""

import argparse
import random
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

from pid_scope.config import PROJECT_DIR, load_settings
from pid_scope.core.pipeline import process_page

sys.path.insert(0, str(PROJECT_DIR / "training"))
from pid_kks import config as training_config  # noqa: E402
from pid_kks.dataset import image_path  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sheet", type=Path, help="also save a picture of 40 random tags with what was read")
    args = parser.parse_args()

    settings = load_settings()
    tags, read, disagree, samples, seconds = 0, 0, [], [], 0.0
    for task in training_config.SPLIT["val"]:
        page = Image.open(image_path(task)).convert("RGB")
        started = time.monotonic()
        items = process_page(page, settings).items
        seconds += time.monotonic() - started
        tags += len(items)
        read += sum(bool(item.tag) for item in items)
        for item in items:
            if item.tag and item.tag.split()[1].startswith("AA") != (item.item_class == "Control Valve"):
                disagree.append((task, item.tag, item.item_class))
            samples.append((page, item))
        print(f"drawing {task}: {len(items)} tags, {sum(bool(i.tag) for i in items)} read")

    count = len(training_config.SPLIT["val"])
    print(f"\n{read} of {tags} tags read as a full KKS code ({read / tags:.1%}); "
          f"{seconds / count:.1f} s per drawing (detection + reading)")
    print(f"code and class disagree on {len(disagree)} tags (check each by eye):")
    for task, tag, item_class in disagree:
        print(f"  drawing {task}: read '{tag}', detector says {item_class}")

    if args.sheet:
        _contact_sheet(random.Random(1).sample(samples, 40), args.sheet)
        print(f"\nsample sheet: {args.sheet} (contains drawing pieces: keep it out of git)")


def _contact_sheet(samples: list, path: Path) -> None:
    sheet = Image.new("RGB", (900, len(samples) * 70), "white")
    draw = ImageDraw.Draw(sheet)
    for row, (page, item) in enumerate(samples):
        crop = page.crop((int(item.box.xmin), int(item.box.ymin), int(item.box.xmax), int(item.box.ymax)))
        crop.thumbnail((300, 64))
        sheet.paste(crop, (5, row * 70 + 3))
        draw.text((320, row * 70 + 25), f"read: '{item.tag}'   detector: {item.item_class}", fill="blue")
    sheet.save(path)


if __name__ == "__main__":
    main()
