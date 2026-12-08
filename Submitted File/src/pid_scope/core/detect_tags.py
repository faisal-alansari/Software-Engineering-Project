"""Step 2: find the KKS tag frames with the fine-tuned YOLO model.

How (the same method that was scored on the test drawings, training/pid_kks/predict.py):
1. Prepare the page as in training: greyscale, short side 3,508 px (prepare_image.py).
2. Cut it into overlapping 1,024 px tiles and let the model find tags in each tile.
   The model keeps only the strongest box on one spot, whatever its class
   ("agnostic NMS"), so one tag does not get a valve box and an instrument box.
3. Move every box back to page pixels and merge the copies that overlapping tiles
   produce (see `merge_copies`).
4. Keep only boxes at or above the confidence threshold (0.25, chosen by the
   validation tile analysis: a missed tag is worse than an extra box the user can exclude).

The detector finds the frame and its class only. It does not read the KKS text.
"""

import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from pid_scope.core.models import Box, Item, Settings
from pid_scope.core.prepare_image import detector_image, tile_starts

# Ultralytics checks connectivity and enables telemetry at import. Inference on
# company drawings must stay local; weights are supplied explicitly below.
os.environ["YOLO_OFFLINE"] = "true"
os.environ["YOLO_AUTOINSTALL"] = "false"
from ultralytics import YOLO  # noqa: E402


class DetectorError(RuntimeError):
    """The model file is missing or cannot be loaded."""


@lru_cache(maxsize=2)
def load_model(weights: str) -> YOLO:
    """Load the model once per process; every drawing reuses it."""
    if not Path(weights).is_file():
        raise DetectorError(f"Model file not found: {weights}. See README, 'The model file'.")
    return YOLO(weights)


def device() -> str:
    """The Mac GPU when there is one, otherwise the CPU."""
    return "mps" if torch.backends.mps.is_available() else "cpu"


def detect_tags(page: Image.Image, settings: Settings) -> list[Item]:
    """All tag frames on one page, with boxes in the page's own pixels."""
    model = load_model(settings.weights)
    image, scale = detector_image(page, settings.target_short_side)
    found = _predict_tiles(model, image, settings)
    kept = merge_copies(found, settings.merge_overlap)

    items = []
    for box in kept:
        if box["conf"] < settings.confidence:
            continue
        x0, y0, x1, y1 = (value / scale for value in box["box"])
        items.append(Item(id=len(items) + 1, item_class=model.names[box["cls"]],
                          box=Box(x0, y0, x1, y1), confidence=round(box["conf"], 3)))
    return items


def _predict_tiles(model: YOLO, image: np.ndarray, settings: Settings) -> list[dict]:
    """Every box the model finds, in pixels of the prepared (rescaled) page."""
    size, height, width = settings.tile_size, *image.shape
    starts = [(x0, y0) for y0 in tile_starts(height, size, settings.tile_overlap)
              for x0 in tile_starts(width, size, settings.tile_overlap)]
    found = []
    for first in range(0, len(starts), settings.batch_size):
        batch = starts[first : first + settings.batch_size]
        # The model was trained on 3-channel tiles, so the grey tile is repeated 3 times.
        tiles = [np.stack([image[y : y + size, x : x + size]] * 3, axis=-1) for x, y in batch]
        # Merge weak copies before thresholding, as in the scored training run.
        results = model.predict(tiles, device=device(), imgsz=size, agnostic_nms=settings.agnostic_nms,
                                conf=settings.collect_confidence, verbose=False)
        for (x0, y0), result in zip(batch, results, strict=True):
            for b, cls, conf in zip(result.boxes.xyxy.tolist(), result.boxes.cls.tolist(),
                                    result.boxes.conf.tolist(), strict=True):
                # A box touching an inner tile edge is probably a cut tag. The page border is not a cut.
                at_edge = ((b[0] <= settings.edge_px and x0 > 0)
                           or (b[1] <= settings.edge_px and y0 > 0)
                           or (b[2] >= size - settings.edge_px and x0 + size < width)
                           or (b[3] >= size - settings.edge_px and y0 + size < height))
                found.append({"cls": int(cls), "conf": float(conf), "at_edge": at_edge,
                              "box": [b[0] + x0, b[1] + y0, b[2] + x0, b[3] + y0]})
    return found


def merge_copies(found: list[dict], merge_overlap: float) -> list[dict]:
    """One box per tag. Overlapping tiles see a tag near their shared strip 2-4 times.

    Whole boxes go first (a tag is always fully inside at least one tile, so a box
    touching a tile edge is the cut copy), then the more confident ones. A box is
    dropped when most of it (> merge_overlap of the smaller box) lies inside a kept box.
    """
    kept: list[dict] = []
    for candidate in sorted(found, key=lambda b: (b["at_edge"], -b["conf"])):
        box = Box(*candidate["box"])
        if all(box.overlap_of_smaller(Box(*k["box"])) <= merge_overlap for k in kept):
            kept.append(candidate)
    return kept
