"""Last step: the export files of an approved drawing (FR-20).

Two files per drawing page:
  - an annotated PDF: a copy of the original page with one mark around the
    tag frame of every Include item, coloured by class (blue = valve tag,
    pink = instrument tag), the colours of the department's GT annotations;
  - one CSV of all items (file, page, type, tag, final status). The user
    filters Include / Exclude in a spreadsheet, so there is no second CSV.

Positions: boxes are in pixels of the page image. They are turned into PDF
points (1/72 inch) by comparing the image size with the page size, so the
marks land on the same place of the original page, also when the PDF page
is stored rotated. An uploaded PNG/JPG becomes a one-page PDF of the same
size, so both kinds of upload are handled the same way.
"""

import csv
from dataclasses import dataclass
from pathlib import Path

import pymupdf
from PIL import Image

from pid_scope.core.models import FinalItem, Settings
from pid_scope.core.prepare_image import IMAGE_SUFFIXES

INCLUDE, EXCLUDE = "Include", "Exclude"
CSV_COLUMNS = ["file_name", "page_no", "type", "tag", "status"]


class ExportError(ValueError):
    """The drawing cannot be exported (for example, an item without a final status)."""


@dataclass
class ExportFiles:
    annotated_pdf: Path
    csv: Path


def export_drawing(source: Path, page_no: int, items: list[FinalItem], settings: Settings,
                   out_dir: Path, page_width_px: int, file_name: str | None = None) -> ExportFiles:
    """Write the annotated PDF and the CSV file for one page of an uploaded file.

    page_width_px: width of the page image the boxes refer to.
    file_name: the name the user knows the file by, for the CSV. The caller
    may store the upload under another name; by default the source's own
    name is used.
    """
    unresolved = [entry.item.id for entry in items if entry.status not in (INCLUDE, EXCLUDE)]
    if unresolved:
        raise ExportError(f"items without a final Include or Exclude status: {unresolved}")

    document, page = _page_copy(source, page_no, settings.pdf_dpi)
    to_points = page_width_px / page.rect.width  # pixels of the page image per PDF point

    # Only Include items are marked; the mark keeps a little space around the frame,
    # so the tag text stays readable.
    for entry in items:
        if entry.status == INCLUDE:
            colour = settings.class_colours.get(entry.item.item_class, settings.default_colour)
            visible = _points(entry, to_points, settings.mark_padding_px)
            page.draw_rect(visible * page.derotation_matrix, color=colour, width=settings.mark_width_pt)

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{source.stem}_page{page_no}"
    files = ExportFiles(out_dir / f"{stem}_annotated.pdf", out_dir / f"{stem}_items.csv")
    document.save(files.annotated_pdf, garbage=3, deflate=True)
    document.close()

    _write_csv(files.csv, [_csv_row(file_name or source.name, page_no, entry) for entry in items])
    return files


def _page_copy(source: Path, page_no: int, pdf_dpi: int) -> tuple[pymupdf.Document, pymupdf.Page]:
    """An in-memory one-page PDF to draw on. The uploaded file itself is never changed."""
    if source.suffix.lower() in IMAGE_SUFFIXES:
        if page_no != 1:
            raise ExportError("an image file has only page 1")
        document = pymupdf.open()
        with Image.open(source) as image:
            width_px, height_px = image.size
        # Same size rule as a rendered PDF page: pixels = points x dpi / 72.
        page = document.new_page(width=width_px * 72 / pdf_dpi, height=height_px * 72 / pdf_dpi)
        page.insert_image(page.rect, filename=str(source))
        return document, page
    document = pymupdf.open(source)
    if not 1 <= page_no <= document.page_count:
        raise ExportError(f"page {page_no} does not exist in {source.name}")
    document.select([page_no - 1])
    return document, document[0]


def _points(entry: FinalItem, to_points: float, padding_px: float) -> pymupdf.Rect:
    """The item's box in PDF points, on the page as it is shown (rotation applied)."""
    box = entry.item.box
    return pymupdf.Rect((box.xmin - padding_px) / to_points, (box.ymin - padding_px) / to_points,
                        (box.xmax + padding_px) / to_points, (box.ymax + padding_px) / to_points)


def _csv_row(file_name: str, page_no: int, entry: FinalItem) -> dict:
    return {"file_name": file_name, "page_no": page_no, "type": entry.item.item_class,
            "tag": entry.item.tag, "status": entry.status}


def _write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
