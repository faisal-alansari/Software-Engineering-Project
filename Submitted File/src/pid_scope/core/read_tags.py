"""Step 3: read the KKS code inside every tag frame the detector found (OCR).

How:
1. Cut each tag out of the page with a small margin, and bring it to a height the
   OCR reads well (tiny tags are enlarged, big ones shrunk).
2. RapidOCR (PP-OCRv5 mobile models) returns the text lines of the tag, e.g.
   ["PI", "MBV21", "CP503"]: an optional function row, the system code, the equipment code.
3. Each line gets a role by its pattern: system = [plant digits] 3 letters + 2 digits
   (MBV21, 11MBL10), equipment = 2 letters + 3 digits [+ side letter] (AA421, CP503b).
   Letters and digits that OCR often confuses (O/0, I/1, S/5, B/8, ...) are corrected by
   position: a digit place gets a digit, a letter place a letter.
4. The tag is "system equipment" (e.g. "MBV21 CP503"). If either part is missing, the
   tag stays empty and the user types it in the review screen.

Tags drawn sideways (rotated sheets) are read again turned by 90 degrees.
The detector's class is not changed by the text; the user sees both.
"""

import re
from functools import lru_cache

import numpy as np
from PIL import Image

from pid_scope.core.models import Item, Settings

DIGIT_FIX = str.maketrans({"O": "0", "D": "0", "Q": "0", "I": "1", "L": "1", "S": "5", "B": "8", "Z": "2", "G": "6"})
LETTER_FIX = str.maketrans({"0": "O", "1": "I", "5": "S", "8": "B", "2": "Z", "6": "G"})
SYSTEM_LINE = re.compile(r"^([0-9OIL]{0,2})([A-Z0-9]{3})([0-9OIDQLSBZG]{2})$")
EQUIPMENT_LINE = re.compile(r"^([A-Z0-9]{2})([0-9OIDQLSBZG]{3})([A-Z]?)$")


@lru_cache(maxsize=1)
def load_ocr():
    """Load the OCR models once per process."""
    from rapidocr import ModelType, OCRVersion, RapidOCR  # loaded only when OCR is used

    return RapidOCR(params={"Det.ocr_version": OCRVersion.PPOCRV5, "Det.model_type": ModelType.MOBILE,
                            "Rec.ocr_version": OCRVersion.PPOCRV5, "Rec.model_type": ModelType.MOBILE})


def read_tags(page: Image.Image, items: list[Item], settings: Settings) -> list[Item]:
    """Fill item.tag for every item whose KKS code can be read."""
    ocr = load_ocr()
    for item in items:
        crop = _tag_crop(page, item, settings)
        tag = _read(ocr, crop)
        if not tag and crop.height > crop.width:  # a tag drawn sideways
            tag = _read(ocr, crop.rotate(90, expand=True)) or _read(ocr, crop.rotate(-90, expand=True))
        item.tag = tag
    return items


def _tag_crop(page: Image.Image, item: Item, settings: Settings) -> Image.Image:
    box = item.box
    pad = settings.ocr_padding * (box.xmax - box.xmin)
    crop = page.crop((int(box.xmin - pad), int(box.ymin - pad), int(box.xmax + pad), int(box.ymax + pad)))
    height = min(max(crop.height, settings.ocr_min_height), settings.ocr_max_height)
    if height != crop.height:
        crop = crop.resize((max(1, round(crop.width * height / crop.height)), height), Image.LANCZOS)
    return crop


def _read(ocr, crop: Image.Image) -> str:
    lines = [re.sub(r"[\s.:]", "", text.upper()) for text in (ocr(np.asarray(crop)).txts or [])]
    return kks_from_lines(lines)


def kks_from_lines(lines: list[str]) -> str:
    """'system equipment' from the OCR lines of one tag, or '' if a part is missing.

    The system line is found first, and the equipment code is looked for only in the
    lines after it: a system code like MBQ13 would otherwise also pass as an equipment code.
    """
    for index, line in enumerate(lines):
        system = _system_code(line)
        if system:
            equipment = next((code for code in map(_equipment_code, lines[index + 1:]) if code), "")
            return f"{system} {equipment}" if equipment else ""
    return ""


def _system_code(line: str) -> str:
    match = SYSTEM_LINE.match(line)
    if not match:
        return ""
    code = match.group(1).translate(DIGIT_FIX) + match.group(2).translate(LETTER_FIX) + \
        match.group(3).translate(DIGIT_FIX)
    return code if re.match(r"^\d{0,2}[A-Z]{3}\d{2}$", code) else ""


def _equipment_code(line: str) -> str:
    match = EQUIPMENT_LINE.match(line)
    if not match:
        return ""
    code = match.group(1).translate(LETTER_FIX) + match.group(2).translate(DIGIT_FIX) + match.group(3).lower()
    return code if re.match(r"^[A-Z]{2}\d{3}[a-z]?$", code) else ""
