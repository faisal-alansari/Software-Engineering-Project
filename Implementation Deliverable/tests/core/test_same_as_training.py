"""The core must prepare drawings and find tags exactly as the model was trained and tested.

The model only works as measured if new drawings get the same rescaling, tiling and
merging as in training (training/pid_kks). These tests compare the two.
The last test needs the company drawings and the model file, which are not in git;
it is skipped when they are missing.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from pid_scope.config import PROJECT_DIR, load_settings
from pid_scope.core.detect_tags import detect_tags, merge_copies
from pid_scope.core.prepare_image import detector_image, tile_starts

sys.path.insert(0, str(PROJECT_DIR / "training"))
from pid_kks import config as training_config  # noqa: E402
from pid_kks import tiling as training_tiling  # noqa: E402

SETTINGS = load_settings()


def test_settings_match_training():
    assert SETTINGS.target_short_side == training_config.TARGET_SHORT_SIDE
    assert SETTINGS.tile_size == training_config.TILE_SIZE
    assert SETTINGS.tile_overlap == training_config.TILE_OVERLAP
    assert SETTINGS.merge_overlap == training_config.MERGE_OVERLAP
    assert SETTINGS.confidence == training_config.FINAL_CONF


@pytest.mark.parametrize("length", [500, 1024, 1025, 3508, 4963, 7016, 18728])
def test_tile_positions_match_training(length):
    assert tile_starts(length, SETTINGS.tile_size, SETTINGS.tile_overlap) == training_tiling.tile_starts(length)


def test_rescaled_page_matches_training(monkeypatch):
    rng = np.random.default_rng(0)
    page = Image.fromarray(rng.integers(0, 256, (4000, 5600), dtype=np.uint8))
    monkeypatch.setattr(training_tiling, "open_drawing", lambda task: page)
    expected, expected_scale = training_tiling.rescaled_drawing(0)
    ours, scale = detector_image(page.convert("RGB"), SETTINGS.target_short_side)
    assert scale == expected_scale and np.array_equal(ours, expected)


def test_merge_keeps_the_whole_box_over_a_cut_copy():
    whole = {"cls": 0, "conf": 0.80, "at_edge": False, "box": [100, 100, 200, 160]}
    cut = {"cls": 0, "conf": 0.95, "at_edge": True, "box": [150, 100, 200, 160]}  # the tile edge cut it
    neighbour = {"cls": 1, "conf": 0.90, "at_edge": False, "box": [300, 100, 400, 160]}
    assert merge_copies([cut, whole, neighbour], SETTINGS.merge_overlap) == [neighbour, whole]


VAL_PREDICTIONS = PROJECT_DIR / "training" / "runs" / "fixed" / "drawings_val.json"


@pytest.mark.skipif(not (VAL_PREDICTIONS.is_file() and Path(SETTINGS.weights).is_file()
                         and training_config.IMAGES_DIR.is_dir()),
                    reason="needs the company drawings and the model file (not in git)")
def test_same_tags_as_the_scored_validation_run():
    from pid_kks.dataset import image_path

    names = {"Control Valve": 0, "Instrument DCS": 1}
    for drawing in json.loads(VAL_PREDICTIONS.read_text())[:3]:
        expected = sorted((p["cls"], round(p["box"][0], 1), round(p["box"][1], 1))
                          for p in drawing["preds"] if p["conf"] >= SETTINGS.confidence)
        items = detect_tags(Image.open(image_path(drawing["task"])).convert("RGB"), SETTINGS)
        found = sorted((names[i.item_class], round(i.box.xmin, 1), round(i.box.ymin, 1)) for i in items)
        assert found == expected, f"drawing {drawing['task']}"
