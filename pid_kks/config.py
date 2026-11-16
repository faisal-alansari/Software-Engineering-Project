"""All paths and settings of the project in one place.

Every value that was decided in Stages 1-2 lives here, with a short note on why
(details and evidence are in history.md).
"""

from pathlib import Path

# --- Paths --------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent

# Raw data exported from Label Studio (never modified)
IMAGES_DIR = ROOT / "images"
RAW_LABELS_DIR = ROOT / "labels"
TASK_MAP_FILE = ROOT / "task_to_image.tsv"
LABEL_STUDIO_EXPORT = ROOT / "annotations_full.json"

# Derived data (rebuilt by the pipeline)
DATA_DIR = ROOT / "data"
LABELS_DIR = DATA_DIR / "labels_2class"
CLASSES_FILE = DATA_DIR / "classes_2class.txt"
DRAWINGS_CSV = DATA_DIR / "drawings.csv"
TILES_DIR = DATA_DIR / "tiles"
TILES_INDEX_CSV = DATA_DIR / "tiles_index.csv"

# Pictures made for checking by eye
OUTPUTS_DIR = ROOT / "outputs"

# --- Classes ------------------------------------------------------------------
# Label Studio exported 35 classes; only these two are used.
RAW_CLASS_IDS = {4: "Control Valve", 15: "Instrument DCS"}
CLASS_REMAP = {"4": "0", "15": "1"}
CLASS_NAMES = ["Control Valve", "Instrument DCS"]

# --- Drawing groups (Step 1.4) ------------------------------------------------
# HARD groups must stay in the same split. G01-G10 come from the README.
# After the visual check: 40 contains the content of 42+43 (G09 extended),
# 27 is a redraw of 1 (G11), 48 is the Siemens original of 25 (G12).
GROUPS = [
    [4, 5, 6],
    [7, 8, 9, 10, 11, 12],
    [15, 16],
    [18, 19],
    [20, 21, 22],
    [23, 24],
    [33, 34],
    [35, 36],
    [40, 42, 43],
    [49, 50],
    [1, 27],
    [25, 48],
]
# SOFT group: the same hydraulic-actuator module drawn for different systems.
TEMPLATE = {t: "hydraulic_actuator" for t in (4, 5, 6, 15, 16, 23, 24, 38)}
# Drawing-style families (from the handoff notes); every other sheet is "cne001".
FAMILY = {1: "siemens2005", 13: "bold", 32: "rotated", 37: "rotated"}
FAMILY |= {t: "doosan_air_intake" for t in range(40, 46)}
FAMILY |= {t: "dpppg" for t in range(47, 51)}
DEFAULT_FAMILY = "cne001"

# Complexity tiers by number of tags per sheet.
TIER_HIGH_MIN, TIER_MEDIUM_MIN = 80, 30

# --- Label fixes (Step 2.1b) --------------------------------------------------
# task -> number of boxes that each cover two stacked tags (the tallest boxes on the sheet).
MERGED_BOXES = {8: 2}

# --- Rescaling and tiling (Steps 2.2-2.3) -------------------------------------
TARGET_SHORT_SIDE = 3508  # px; A3 at 300 dpi. Drawings are only shrunk, never enlarged.
TILE_SIZE = 1024  # px
TILE_OVERLAP = 256  # px; must be larger than the biggest tag (207 px after rescaling)
KEEP_FRACTION = 0.6  # keep a cut tag if at least 60% of its area is inside the tile
INK_THRESHOLD = 128  # grey value below which a pixel counts as ink
MIN_INK = 0.002  # tiles with less ink (and no tags) are blank paper and skipped

# --- Split (Step 3.2, option C1) ----------------------------------------------
# Split by drawing; hard groups and the hydraulic template family stay together
# (the whole template family is in train, so no near-copies are in val/test).
SPLIT = {
    "train": [
        1,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        11,
        12,
        13,
        15,
        16,
        17,
        18,
        19,
        23,
        24,
        25,
        26,
        27,
        28,
        29,
        32,
        37,
        38,
        40,
        41,
        42,
        43,
        44,
        46,
        48,
        49,
        50,
    ],  # fmt: skip
    "val": [14, 30, 31, 33, 34, 35, 36, 47],
    "test": [2, 3, 20, 21, 22, 39, 45],
}
DATA_YAML = DATA_DIR / "data.yaml"  # YOLO dataset file; tile lists go to data/<split>.txt
