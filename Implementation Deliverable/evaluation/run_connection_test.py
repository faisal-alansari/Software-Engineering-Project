"""Test how well a model finds connections between already-known symbols.

The symbols are taken from the answer key, so every symbol is marked
correctly and the test measures only how well the model follows lines.

Examples (run from the "Implementation Deliverable" folder):
    uv run python -m evaluation.run_connection_test --model claude_opus55 --count 1 --dry-run
    uv run python -m evaluation.run_connection_test --model claude_opus55 --count 1

Each run saves the found pairs, the numbered drawing that was sent, and one
summary row in evaluation/results/connection_summary.csv.
"""

import argparse
import csv
import json
from dataclasses import asdict
from datetime import datetime

from evaluation.answer_key import load_answer_key
from evaluation.run_reading_test import DATASETS, DEFAULT_SEED, RESULTS_DIR, pick_pages
from pid_scope.config import get_api_key, load_models, load_prompt, load_settings, load_targets
from pid_scope.core.connections import draw_numbered_marks, find_connections
from pid_scope.core.models import Item
from pid_scope.core.prepare_image import load_pages, make_tiles, resize
from pid_scope.core.trace_lines import networks_to_pairs, trace_connections

SUMMARY_FILE = RESULTS_DIR / "connection_summary.csv"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--method", choices=("model", "code"), default="model",
                        help="model = ask an LLM; code = trace lines with code only (free)")
    parser.add_argument("--model", help="a name from config/models.toml (needed for --method model)")
    parser.add_argument("--dataset", choices=DATASETS, default="synthetic")
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--pages", help="exact drawing numbers, e.g. 227,452")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--max-cost", type=float, default=1.0, help="stop when this many US dollars are spent")
    parser.add_argument("--note", default="")
    parser.add_argument("--dry-run", action="store_true", help="save the numbered drawing only; no API calls")
    args = parser.parse_args()

    use_code = args.method == "code"
    if not use_code and not args.model:
        parser.error("--model is needed for --method model")
    spec = None if use_code else load_models()[args.model]
    method_name = "code" if use_code else spec.name
    settings, targets = load_settings(), load_targets()
    prompt = load_prompt("connection_prompt")
    page_paths = pick_pages(args.dataset, args.count, args.seed, args.pages)
    run_dir = RESULTS_DIR / f"{datetime.now():%Y%m%d-%H%M%S}_connections_{method_name}_{args.dataset}"
    run_dir.mkdir(parents=True)
    api_key = None if (args.dry_run or use_code) else get_api_key()

    key_total = found_total = correct_total = 0
    seconds, cost, calls, failed = [], 0.0, 0, 0
    for path in page_paths:
        page = load_pages(path, settings.pdf_dpi)[0]
        key = load_answer_key(path.with_suffix(".graphml"))
        # Number the answer-key symbols 1, 2, 3 ... and remember which number is which symbol.
        number_to_node = {n: symbol.node_id for n, symbol in enumerate(key.symbols, start=1)}
        items = [Item(n, symbol.item_class, symbol.box) for n, symbol in enumerate(key.symbols, start=1)]

        marked = draw_numbered_marks(page, items)
        preview = marked.copy()
        preview.thumbnail((3500, 3500))
        preview.save(run_dir / f"{path.stem}_numbered.png")
        if args.dry_run:
            tiles = make_tiles(resize(marked, settings.connection_scale),
                               settings.connection_tile_size, settings.connection_tile_overlap)
            print(f"{path.name}: {len(items)} symbols numbered, {len(tiles)} pieces, "
                  f"{len(key.connections)} key connections. Numbered drawing saved; no calls made.")
            continue

        started = datetime.now()
        if use_code:
            pairs, call_stats = networks_to_pairs(trace_connections(page, items)), []
        else:
            pairs, call_stats = find_connections(page, items, spec, settings, prompt, api_key)
        page_seconds = (datetime.now() - started).total_seconds()
        correct = sum(frozenset((number_to_node[a], number_to_node[b])) in key.connections for a, b in pairs)
        page_cost = sum(c.cost_usd for c in call_stats)
        page_failed = sum(1 for c in call_stats if c.error)

        key_total += len(key.connections)
        found_total += len(pairs)
        correct_total += correct
        seconds.append(page_seconds)
        cost += page_cost
        calls += len(call_stats)
        failed += page_failed
        recall = correct / len(key.connections) if key.connections else 0.0
        precision = correct / len(pairs) if pairs else 0.0
        print(f"{path.name}: found {len(pairs)} pairs, {correct} correct of {len(key.connections)} real -> "
              f"recall {recall:.0%}, precision {precision:.0%}, {page_seconds:.0f} s, ${page_cost:.4f}, "
              f"failed calls {page_failed}/{len(call_stats)}")
        (run_dir / f"{path.stem}.json").write_text(json.dumps({
            "pairs": pairs, "number_to_node": number_to_node,
            "calls": [asdict(c) for c in call_stats], "seconds": page_seconds,
        }, indent=1))
        if cost >= args.max_cost:
            print(f"Stopped: spent ${cost:.2f}, limit ${args.max_cost:.2f}.")
            break

    if args.dry_run:
        print(f"Numbered drawings are in {run_dir}")
        return

    pages_done = len(seconds)
    recall = correct_total / key_total if key_total else 0.0
    precision = correct_total / found_total if found_total else 0.0
    recall_ok = recall >= targets["connection_recall"]
    precision_ok = precision >= targets["connection_precision"]
    passed = recall_ok and precision_ok and failed == 0
    print(f"\n== {method_name}, connections on {pages_done} {args.dataset} page(s) ==")
    print(f"  connection_recall     {recall:.3f}  {'PASS' if recall_ok else 'FAIL'}")
    print(f"  connection_precision  {precision:.3f}  {'PASS' if precision_ok else 'FAIL'}")
    print(f"  seconds_per_page      {sum(seconds) / pages_done:.1f}")
    print(f"  cost_per_page         {cost / pages_done:.4f}")
    print(f"  failed calls {failed}/{calls}; total cost ${cost:.4f}   (details in {run_dir.name})")

    row = {
        "run": run_dir.name, "model": method_name, "openrouter_id": "" if use_code else spec.openrouter_id, "dataset": args.dataset,
        "pages": " ".join(p.stem for p in page_paths[:pages_done]), "symbols_from": "answer key",
        "scale": settings.connection_scale, "tile_size": settings.connection_tile_size,
        "tile_overlap": settings.connection_tile_overlap,
        "connection_recall": round(recall, 4), "connection_precision": round(precision, 4),
        "seconds_per_page": round(sum(seconds) / pages_done, 1), "cost_per_page": round(cost / pages_done, 4),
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
