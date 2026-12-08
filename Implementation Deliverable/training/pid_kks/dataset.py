"""Reading drawings and YOLO label files.

A YOLO label line is: class x_center y_center width height (all 0-1, relative to the image).
"""

import struct
from functools import cache
from pathlib import Path

from PIL import Image

from pid_kks import config

Image.MAX_IMAGE_PIXELS = None  # our drawings are larger than Pillow's default safety limit

Box = tuple[int, float, float, float, float]  # (class, x_center, y_center, width, height)


@cache
def task_images() -> dict[int, str]:
    """Label Studio task id -> image file name."""
    lines = config.TASK_MAP_FILE.read_text().splitlines()[1:]
    return {int(task): name for task, name in (line.split("\t") for line in lines)}


def image_path(task: int) -> Path:
    return config.IMAGES_DIR / task_images()[task]


def label_path(task: int, labels_dir: Path = config.RAW_LABELS_DIR) -> Path:
    return labels_dir / f"{Path(task_images()[task]).stem}.txt"


def read_label_rows(path: Path) -> list[list[str]]:
    """Label file as rows of text fields (keeps the exact number formatting)."""
    return [line.split() for line in path.read_text().splitlines() if line.strip()]


def write_label_rows(path: Path, rows: list[list[str]]) -> None:
    path.write_text("".join(" ".join(row) + "\n" for row in rows))


def read_boxes(task: int, labels_dir: Path = config.RAW_LABELS_DIR) -> list[Box]:
    return [(int(c), *map(float, rest)) for c, *rest in read_label_rows(label_path(task, labels_dir))]


def png_size(path: Path) -> tuple[int, int]:
    """Width and height from the PNG header, without decoding the image."""
    with open(path, "rb") as f:
        header = f.read(24)
    return struct.unpack(">II", header[16:24])


def open_drawing(task: int, mode: str = "L") -> Image.Image:
    return Image.open(image_path(task)).convert(mode)
