"""Run the reading test for one model on a sample of public drawings.

Examples (run from the "Implementation Deliverable" folder):
    uv run python -m evaluation.run_reading_test --model qwen35_flash --count 1 --dry-run
    uv run python -m evaluation.run_reading_test --model qwen35_flash --count 1
    uv run python -m evaluation.run_reading_test --model gpt6_luna --count 5

The same drawings are picked every time for the same --seed and --count, so
all models are compared on identical pages. Each run saves the raw model
output, an overlay image per page and one summary row in
evaluation/results/reading_summary.csv.
"""

import argparse
import csv
import json
import random
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw

from evaluation.answer_key import AnswerKey, load_answer_key
from evaluation.metrics import PageCounts, count_page, match_items, rates
from pid_scope.config import get_api_key, load_models, load_prompt, load_settings, load_targets, path_setting
from pid_scope.core.models import ITEM_CLASSES
from pid_scope.core.pipeline import read_page
from pid_scope.core.prepare_image import load_pages, make_tiles, resize
from pid_scope.core.trace_lines import networks_to_pairs, trace_connections

DATASETS = {"synthetic": "Dataset PID", "open100": "PID2Graph OPEN100"}
RESULTS_DIR = Path(__file__).parent / "results"
SUMMARY_FILE = RESULTS_DIR / "reading_summary.csv"
DEFAULT_SEED = 20261111


def pick_pages(dataset: str, count: int, seed: int, pages: str | None) -> list[Path]:
    folder = path_setting("public_pid_dir") / DATASETS[dataset]
    if pages:
        return [folder / f"{name.strip()}.png" for name in pages.split(",")]
    all_pages = sorted(folder.glob("*.png"), key=lambda p: int(p.stem))
    return random.Random(seed).sample(all_pages, count)


def save_overlay(image: Image.Image, key: AnswerKey, found, matches: dict, out_path: Path) -> None:
    """Green = answer key, blue = found and matched, red = found but wrong (no match)."""
    canvas = image.copy()
    draw = ImageDraw.Draw(canvas)
    width = max(2, image.width // 1500)
    for symbol in key.symbols:
        b = symbol.box
        draw.rectangle((b.xmin, b.ymin, b.xmax, b.ymax), outline=(0, 170, 0), width=width)
    for item in found:
        b = item.box
        colour = (0, 90, 255) if item.id in matches else (230, 0, 0)
        draw.rectangle((b.xmin, b.ymin, b.xmax, b.ymax), outline=colour, width=width)
    canvas.thumbnail((3000, 3000))
    canvas.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True, help="a name from config/models.toml")
    parser.add_argument("--dataset", choices=DATASETS, default="synthetic")
    parser.add_argument("--count", type=int, default=1, help="number of drawings to test")
    parser.add_argument("--pages", help="exact drawing numbers instead of a random sample, e.g. 348,412")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--max-cost", type=float, default=1.0, help="stop when this many US dollars are spent")
    parser.add_argument("--note", default="", help="a short note saved with the summary row")
    parser.add_argument("--box-format", help="try a different box format than the one in models.toml")
    parser.add_argument("--scale", type=float, help="try a different image scale than settings.toml")
    parser.add_argument("--tile-size", type=int, help="try a different tile size than settings.toml")
    parser.add_argument("--tile-overlap", type=int, help="try a different tile overlap than settings.toml")
    parser.add_argument("--connections", choices=("model", "code"), default="model",
                        help="model = connections from the reading model; code = trace lines with code "
                             "between the symbols the model found (the full chain)")
    parser.add_argument("--dry-run", action="store_true", help="show what would be sent; no API calls")
    args = parser.parse_args()

    spec = load_models()[args.model]
    if args.box_format:
        spec.box_format = args.box_format
    settings, prompt, targets = load_settings(), load_prompt(), load_targets()
    # Overrides let one test try other settings without editing the config file.
    if args.scale:
        settings.image_scale = args.scale
    if args.tile_size:
        settings.tile_size = args.tile_size
    if args.tile_overlap:
        settings.tile_overlap = args.tile_overlap
    page_paths = pick_pages(args.dataset, args.count, args.seed, args.pages)

    if args.dry_run:
        for path in page_paths:
            page = load_pages(path, settings.pdf_dpi)[0]
            tiles = make_tiles(resize(page, settings.image_scale), settings.tile_size, settings.tile_overlap)
            key = load_answer_key(path.with_suffix(".graphml"))
            print(f"{path.name}: {page.width}x{page.height} px -> {len(tiles)} tiles, "
                  f"{len(key.symbols)} key symbols, {len(key.connections)} key connections")
        print(f"Model: {spec.name} ({spec.openrouter_id}), box format {spec.box_format}. No calls made.")
        return

    api_key = get_api_key()
    run_dir = RESULTS_DIR / f"{datetime.now():%Y%m%d-%H%M%S}_{spec.name}_{args.dataset}"
    run_dir.mkdir(parents=True)
    total = PageCounts()
    seconds, cost, calls, failed = [], 0.0, 0, 0

    for path in page_paths:
        page = load_pages(path, settings.pdf_dpi)[0]
        key = load_answer_key(path.with_suffix(".graphml"))
        result = read_page(page, spec, settings, prompt, api_key)
        if args.connections == "code":
            # Full chain: the model's own symbol boxes, then code follows the lines between them.
            result.connections = networks_to_pairs(trace_connections(page, result.items))
        counts = count_page(result.items, result.connections, key)
        total.add(counts)
        seconds.append(result.seconds)
        cost += result.cost_usd
        calls += len(result.calls)
        failed += result.failed_calls

        page_rates = rates(counts)
        print(f"{path.name}: found {counts.found_items}/{counts.key_symbols} key symbols, "
              f"recall {page_rates['symbol_recall']:.0%}, precision {page_rates['symbol_precision']:.0%}, "
              f"connections {page_rates['connection_recall']:.0%}, {result.seconds:.0f} s, "
              f"${result.cost_usd:.4f}, failed calls {result.failed_calls}/{len(result.calls)}")
        (run_dir / f"{path.stem}.json").write_text(json.dumps({
            "items": [asdict(item) for item in result.items],
            "connections": result.connections,
            "calls": [asdict(call) for call in result.calls],
            "seconds": result.seconds,
        }, indent=1))
        save_overlay(page, key, result.items, match_items(result.items, key), run_dir / f"{path.stem}_overlay.png")
        if cost >= args.max_cost:
            print(f"Stopped: spent ${cost:.2f}, limit ${args.max_cost:.2f}.")
            break

    pages_done = len(seconds)
    summary = rates(total)
    summary.update({
        "seconds_per_page": sum(seconds) / pages_done,
        "cost_per_page": cost / pages_done,
    })
    checks = {
        "symbol_recall": summary["symbol_recall"] >= targets["symbol_recall"],
        "symbol_precision": summary["symbol_precision"] >= targets["symbol_precision"],
        "class_accuracy": summary["class_accuracy"] >= targets["class_accuracy"],
        "connection_recall": summary["connection_recall"] >= targets["connection_recall"],
        "connection_precision": summary["connection_precision"] >= targets["connection_precision"],
        "seconds_per_page": summary["seconds_per_page"] <= targets["max_seconds_per_page"],
        "cost_per_page": summary["cost_per_page"] <= targets["max_cost_per_page"],
    }
    passed = all(checks.values()) and failed == 0

    print(f"\n== {spec.name} on {pages_done} {args.dataset} page(s) ==")
    for name, value in summary.items():
        mark = "" if name not in checks else ("  PASS" if checks[name] else "  FAIL")
        print(f"  {name:28s} {value:.3f}{mark}")
    print(f"  failed calls {failed}/{calls}; total cost ${cost:.4f}")
    print(f"  overall: {'PASS' if passed else 'FAIL'}   (details in {run_dir.name})")

    row = {
        "run": run_dir.name, "model": spec.name, "openrouter_id": spec.openrouter_id,
        "dataset": args.dataset, "pages": " ".join(p.stem for p in page_paths[:pages_done]),
        "image_scale": settings.image_scale, "tile_size": settings.tile_size,
        "tile_overlap": settings.tile_overlap,
        **{name: round(value, 4) for name, value in summary.items() if not name.startswith("recall_")},
        # Fixed columns per class, so every row of the CSV has the same layout.
        **{f"recall_{c}": round(summary[f"recall_{c}"], 4) if f"recall_{c}" in summary else ""
           for c in ITEM_CLASSES},
        "failed_calls": failed, "total_calls": calls, "total_cost": round(cost, 4),
        "passed": passed, "note": args.note,
    }
    new_file = not SUMMARY_FILE.exists()
    with open(SUMMARY_FILE, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(row))
        if new_file:
            writer.writeheader()
        writer.writerow(row)


if __name__ == "__main__":
    main()
