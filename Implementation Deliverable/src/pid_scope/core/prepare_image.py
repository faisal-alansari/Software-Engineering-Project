"""Step 1: turn the uploaded file into page images and cut them into tiles.

Why tiles: a full P&ID page has 100+ small symbols. Models see small details
better in smaller pieces, and the pieces can be sent in parallel, so the
whole page is read faster.
"""

from pathlib import Path

import pymupdf
from PIL import Image

from pid_scope.core.models import Tile

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}


class UnsupportedFileError(ValueError):
    """The file is not an image or PDF the system can read."""


def load_pages(path: Path, pdf_dpi: int) -> list[Image.Image]:
    """Return one RGB image per page. An image file is a single page."""
    suffix = path.suffix.lower()
    if suffix in IMAGE_SUFFIXES:
        try:
            return [Image.open(path).convert("RGB")]
        except OSError as error:
            raise UnsupportedFileError(f"Cannot read image {path.name}: {error}") from error
    if suffix == ".pdf":
        return _render_pdf(path, pdf_dpi)
    raise UnsupportedFileError(f"Unsupported file type: {path.name}")


def _render_pdf(path: Path, pdf_dpi: int) -> list[Image.Image]:
    # Each PDF page is one drawing. PyMuPDF applies the page's stored
    # rotation while rendering, so the image matches what a viewer shows.
    try:
        document = pymupdf.open(path)
    except (pymupdf.FileDataError, RuntimeError) as error:
        raise UnsupportedFileError(f"Cannot open PDF {path.name}: {error}") from error
    if document.needs_pass:
        raise UnsupportedFileError(f"PDF {path.name} is password protected")
    zoom = pdf_dpi / 72  # PDF positions are in points (1/72 inch)
    pages = []
    for page in document:
        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
        pages.append(Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples))
    return pages


def resize(image: Image.Image, scale: float) -> Image.Image:
    """Shrink (or keep) the page. Fewer pixels = fewer tiles and lower cost."""
    if scale == 1.0:
        return image
    new_size = (round(image.width * scale), round(image.height * scale))
    return image.resize(new_size, Image.LANCZOS)


def make_tiles(image: Image.Image, tile_size: int, overlap: int) -> list[Tile]:
    """Cut the page into overlapping square tiles that together cover all of it."""
    x_starts = _tile_starts(image.width, tile_size, overlap)
    y_starts = _tile_starts(image.height, tile_size, overlap)
    tiles = []
    for y in y_starts:
        for x in x_starts:
            crop = image.crop((x, y, min(x + tile_size, image.width), min(y + tile_size, image.height)))
            tiles.append(Tile(image=crop, x_offset=x, y_offset=y))
    return tiles


def _tile_starts(length: int, tile_size: int, overlap: int) -> list[int]:
    # Step forward by (tile - overlap). The last tile is pushed back so it
    # ends exactly at the page edge instead of hanging over it.
    if length <= tile_size:
        return [0]
    step = tile_size - overlap
    starts = list(range(0, length - tile_size, step))
    starts.append(length - tile_size)
    return starts
