"""Command line: `uv run python -m pid_kks <command>`.

Each command is one step of the project (see README.md, "Training guide"):

  Stage 1 — understand the data
    inventory      1.1  files and labels match, labels are valid
    sizes          1.2  drawing sizes and tag sizes in pixels
    tag-crops      1.3  picture: tags at full size vs. whole sheet resized
    table          1.4  data/drawings.csv (+ quality report)
    pairs A-B ...  1.4b picture: two drawings side by side (copy check)
    overview       1.4c pictures: every drawing with its labels

  Stage 2 — prepare the data
    labels         2.1  training labels: class remap + merged-box fix
    scale-rules    2.2  compare rescale rules
    tile           2.3  rescale + cut into tiles
    tile-samples   2.4  picture: sample tiles with labels
    prepare             labels + tile (rebuild all derived data)

  Stage 3 — split
    split          3.3  train/val/test tile lists + data.yaml, leak check

  Stage 4 — train
    train NAME [--epochs N] [--batch B]  4.x  train YOLO11s -> runs/NAME (--epochs 1 = quick test)

  Stage 5 — validate (val set only)
    mistakes [--conf C] [--weights RUN]  5.1  count missed tags / false alarms / mix-ups, pictures of each
    disagreements        5.1c tags where model and label disagree (train + val), list + pictures
    threshold [--weights RUN]  5.2  confidences of real tags vs false alarms on val, threshold table
    drawings --split val      5.3  predict whole drawings (tiles + merge) and score them
    drawings --split test --final   Stage 6: the ONE final test run (needs --final)
    label-crops TASK ... 5.1e every labelled tag of these drawings, grouped by label (no model)
"""

import argparse

from pid_kks import analysis, config, evaluate, labels, predict, split, tiling, train, visualize


def _pair(text: str) -> tuple[int, int]:
    a, b = text.split("-")
    return int(a), int(b)


def main() -> None:
    parser = argparse.ArgumentParser(prog="pid_kks", description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inventory", "sizes", "tag-crops", "table", "overview", "labels", "scale-rules", "tile",
                 "tile-samples", "prepare", "split"):  # fmt: skip
        commands.add_parser(name)
    commands.add_parser("pairs").add_argument("pairs", nargs="+", type=_pair, help="e.g. 1-27 4-24")
    train_parser = commands.add_parser("train")
    train_parser.add_argument("name", help="run name, results go to runs/NAME")
    train_parser.add_argument("--epochs", type=int, help="override the number of epochs (1 = quick test)")
    train_parser.add_argument("--batch", type=int, help="override the batch size (bigger GPU -> bigger batch)")
    commands.add_parser("threshold").add_argument("--weights", default=config.FINAL_WEIGHTS, help="run name in runs/")
    drawings_parser = commands.add_parser("drawings")
    drawings_parser.add_argument("--split", choices=["train", "val", "test"], default="val")
    drawings_parser.add_argument("--final", action="store_true", help="required for the test set (Stage 6)")
    commands.add_parser("disagreements")
    commands.add_parser("label-crops").add_argument("tasks", nargs="+", type=int)
    mistakes_parser = commands.add_parser("mistakes")
    mistakes_parser.add_argument("--conf", type=float, default=0.25, help="threshold for the pictures")
    mistakes_parser.add_argument("--weights", default=config.FINAL_WEIGHTS, help="run name in runs/")
    args = parser.parse_args()

    match args.command:
        case "inventory":
            analysis.inventory()
        case "sizes":
            analysis.sizes()
        case "tag-crops":
            visualize.tag_crops()
        case "table":
            analysis.drawing_table()
            print()
            analysis.quality_report()
        case "pairs":
            visualize.compare_pairs(args.pairs)
        case "overview":
            visualize.overview()
        case "labels":
            labels.build_training_labels()
        case "scale-rules":
            analysis.scale_rules()
        case "tile":
            tiling.tile_all()
        case "tile-samples":
            visualize.tile_samples()
        case "prepare":
            labels.build_training_labels()
            tiling.tile_all()
        case "split":
            split.build_split()
        case "train":
            train.train(args.name, args.epochs, args.batch)
        case "label-crops":
            visualize.label_crops(args.tasks)
        case "threshold":
            evaluate.threshold(args.weights)
        case "drawings":
            if args.split == "test" and not args.final:
                parser.error("the test set is used once, in Stage 6: add --final to run it")
            predict.evaluate_drawings(args.split)
        case "disagreements":
            evaluate.disagreements()
        case "mistakes":
            evaluate.mistakes(args.conf, args.weights)


if __name__ == "__main__":
    main()
