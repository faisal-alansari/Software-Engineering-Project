"""The main flow of the core. Read this file first.

process_page() runs the whole flow for one drawing page:
  prepare the page -> find the KKS tag frames (fine-tuned YOLO model)
  -> read the KKS code inside each frame (OCR).
Every tag found starts as Include. There are no selection criteria: the user
excludes what is not wanted in the review screen, then approves, and
marking_export.export_drawing() writes the annotated PDF and the CSV file.
"""

import time
from pathlib import Path

from PIL import Image

from pid_scope.core.detect_tags import detect_tags
from pid_scope.core.models import ReadResult, Settings
from pid_scope.core.prepare_image import load_pages
from pid_scope.core.read_tags import read_tags

# The status every found tag starts with. The user changes it to Exclude where needed.
INITIAL_STATUS = "Include"


def process_file(path: Path, settings: Settings) -> list[ReadResult]:
    """Process every page of an uploaded file (an image has one page)."""
    pages = load_pages(path, settings.pdf_dpi, settings.max_page_px)
    return [process_page(page, settings) for page in pages]


def process_page(page: Image.Image, settings: Settings) -> ReadResult:
    """The whole flow for one page."""
    started = time.monotonic()
    # The detector prepares the page itself (greyscale, rescale, tiles), finds the tag
    # frames and returns them in the page's own pixels, ready for review and export.
    items = detect_tags(page, settings)
    # The detector finds the frame and its class; OCR adds the KKS text. A tag that
    # cannot be read stays empty for the user to type.
    if settings.ocr_enabled:
        items = read_tags(page, items, settings)
    return ReadResult(items=items, seconds=time.monotonic() - started)
