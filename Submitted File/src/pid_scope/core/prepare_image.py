"""Step 1: turn the uploaded file into page images, and a page into what the detector sees.

The detector was trained on drawings prepared in a fixed way (training/pid_kks/tiling.py).
It only works well if new drawings are prepared the same way, so the functions
`detector_image` and `tile_starts` below repeat those training rules exactly.
A test (tests/core/test_same_as_training.py) checks that they stay identical.
"""

import math
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}

# The company drawings are large (up to about 19,000 px wide). Pillow refuses
# such images by default as a safety guard; our own uploads are trusted to that size.
Image.MAX_IMAGE_PIXELS = 400_000_000


class UnsupportedFileError(ValueError):
    """The file is not an image or PDF the system can read."""


def load_pages(path: Path, pdf_dpi: int, max_page_px: int) -> list[Image.Image]:
    """Return one RGB image per page. An image file is a single page."""
    suffix = path.suffix.lower()
    if suffix in IMAGE_SUFFIXES:
        try:
            return [Image.open(path).convert("RGB")]
        except ModuleNotFoundError as error:
            # Ultralytics wraps Pillow and tries an optional HEIF decoder when bytes
            # are unrecognised. HEIF is outside our PNG/JPG inputs; never install it.
            if error.name != "pi_heif":
                raise
            raise UnsupportedFileError(f"Cannot read image {path.name}: invalid PNG or JPG") from error
        except OSError as error:
            raise UnsupportedFileError(f"Cannot read image {path.name}: {error}") from error
    if suffix == ".pdf":
        return _render_pdf(path, pdf_dpi, max_page_px)
    raise UnsupportedFileError(f"Unsupported file type: {path.name}")


def _render_pdf(path: Path, pdf_dpi: int, max_page_px: int) -> list[Image.Image]:
    # Each PDF page is one drawing. The training drawings were made from the same PDFs
    # at 300-400 DPI, so 300 DPI gives the detector the same detail. A few PDFs have
    # huge page sizes; their long side is capped so the image stays manageable.
    # PyMuPDF applies the page's stored rotation, so the image matches what a viewer shows.
    try:
        document = pymupdf.open(path)
    except (pymupdf.FileDataError, RuntimeError) as error:
        raise UnsupportedFileError(f"Cannot open PDF {path.name}: {error}") from error
    if document.needs_pass:
        raise UnsupportedFileError(f"PDF {path.name} is password protected")
    pages = []
    for page in document:
        zoom = min(pdf_dpi / 72, max_page_px / max(page.rect.width, page.rect.height))
        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
        pages.append(Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples))
    return pages


def detector_image(page: Image.Image, target_short_side: int) -> tuple[np.ndarray, float]:
    """The page as the detector sees it: greyscale, short side shrunk to `target_short_side`.

    Why: the drawings were scanned at very different resolutions, so the same tag can be
    40 px on one drawing and 400 px on another. Bringing every drawing to the same short
    side (A3 at 300 DPI) makes tags a similar size. Drawings are never enlarged.
    Returns the image and the scale factor, so boxes can be moved back to page pixels.
    """
    grey = page.convert("L")
    width, height = grey.size
    scale = min(1.0, target_short_side / min(width, height))
    if scale < 1:
        grey = grey.resize((round(width * scale), round(height * scale)), Image.LANCZOS, reducing_gap=3.0)
    return np.asarray(grey), scale


def tile_starts(length: int, tile_size: int, overlap: int) -> list[int]:
    """Evenly spaced tile positions covering `length`, with at least `overlap` between tiles.

    The overlap is larger than the biggest tag, so every tag is fully inside at least one tile.
    """
    count = math.ceil((length - tile_size) / (tile_size - overlap)) + 1
    if count <= 1:
        return [0]
    return [round(i * (length - tile_size) / (count - 1)) for i in range(count)]
