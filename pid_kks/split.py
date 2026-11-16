"""Step 3.3: build the train / val / test tile lists and data.yaml for YOLO.

No tiles are copied. Each split is a text file that lists the tile images of its
drawings (paths start with "./", which YOLO reads as relative to the list file).
YOLO finds each label by replacing /images/ with /labels/ in the path.
"""

import csv
from collections import Counter

from pid_kks import config
from pid_kks.dataset import read_boxes


def _check_split(drawings: dict[int, dict]) -> list[str]:
    """Every drawing in exactly one split; no hard group or template family across splits."""
    problems = []
    where = {}
    for name, tasks in config.SPLIT.items():
        for task in tasks:
            if task in where:
                problems.append(f"task {task} is in both {where[task]} and {name}")
            where[task] = name
    for task in sorted(set(drawings) - set(where)):
        problems.append(f"task {task} is in no split")
    for task in sorted(set(where) - set(drawings)):
        problems.append(f"task {task} is in a split but not in drawings.csv")

    for column in ("group", "template"):
        members = {}
        for task, row in drawings.items():
            if row[column]:
                members.setdefault(row[column], []).append(task)
        for key, tasks in members.items():
            splits = {where.get(t) for t in tasks}
            if len(splits) > 1:
                problems.append(f"{column} {key} {sorted(tasks)} crosses splits: {sorted(map(str, splits))}")
    # The groups in config.py must agree with the group column (same check, second source).
    for group in config.GROUPS:
        if len({where.get(t) for t in group}) > 1:
            problems.append(f"config group {group} crosses splits")
    return problems


def build_split() -> None:
    with open(config.DRAWINGS_CSV) as f:
        drawings = {int(r["task"]): r for r in csv.DictReader(f)}
    with open(config.TILES_INDEX_CSV) as f:
        tiles = [r for r in csv.DictReader(f) if r["kept"] == "1"]

    problems = _check_split(drawings)

    print(
        f"{'split':5} | draw | tiles | w/ tags | empty | boxes (sheets) | box instances (tiles) | valve % | tiers H/M/L"
    )
    for name, tasks in config.SPLIT.items():
        lines = []
        split_tiles = [t for t in tiles if int(t["task"]) in tasks]
        for t in split_tiles:
            folder = config.TILES_DIR / f"task_{int(t['task']):02}"
            image = folder / "images" / f"{t['tile']}.png"
            label = folder / "labels" / f"{t['tile']}.txt"
            if not image.exists() or not label.exists():
                problems.append(f"missing image or label for tile {t['tile']}")
            lines.append(f"./{image.relative_to(config.DATA_DIR)}")
        (config.DATA_DIR / f"{name}.txt").write_text("".join(f"{line}\n" for line in lines))

        rows = [drawings[t] for t in tasks if t in drawings]
        # Count from the training labels (after the task 8 fix), not the raw counts in drawings.csv.
        classes = [box[0] for t in tasks for box in read_boxes(t, config.LABELS_DIR)]
        boxes, valves = len(classes), classes.count(0)
        tiers = Counter(r["tier"] for r in rows)
        with_tags = sum(int(t["boxes"]) > 0 for t in split_tiles)
        print(
            f"{name:5} | {len(tasks):4} | {len(split_tiles):5} | {with_tags:7} | {len(split_tiles) - with_tags:5} | "
            f"{boxes:14} | {sum(int(t['boxes']) for t in split_tiles):21} | {100 * valves / boxes:6.0f}% | "
            f"{tiers['high']}/{tiers['medium']}/{tiers['low']}"
        )

    names = "\n".join(f"  {i}: {n}" for i, n in enumerate(config.CLASS_NAMES))
    config.DATA_YAML.write_text(
        f"# Built by `python -m pid_kks split` (Step 3.3). Split C1, see config.SPLIT.\n"
        f"path: {config.DATA_DIR}\ntrain: train.txt\nval: val.txt\ntest: test.txt\nnames:\n{names}\n"
    )
    print(f"\nwrote {', '.join(f'{n}.txt' for n in config.SPLIT)} and {config.DATA_YAML.name} in {config.DATA_DIR}")
    print("PROBLEMS:", problems or "none")
