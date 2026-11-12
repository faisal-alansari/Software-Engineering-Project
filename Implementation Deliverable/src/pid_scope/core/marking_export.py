"""Last step: the export files of an approved drawing (criteria Section 6, FR-20).

Three files per drawing page:
  - an annotated PDF: a copy of the original page with one mark around the
    symbol of every Include item (K01, K02, K04; on the synthetic drawings
    the mark goes around the symbol, not the tag block);
  - a CSV of all items, and a CSV of the Include items only.

Positions: the model read a page image rendered at `pdf_dpi`. Its pixel
boxes are turned into PDF points (1/72 inch) so the marks land on the same
place of the original page, also when the PDF page is stored rotated. An
uploaded PNG/JPG becomes a one-page PDF of the same size, so both kinds of
upload are handled the same way.

Export happens only after approval: the user has resolved every Review
item, so a Review status here is an error (K01: Review never appears in an
export).
"""

import csv
from dataclasses import dataclass
from pathlib import Path

import pymupdf
from PIL import Image

from pid_scope.core.models import FinalItem, Settings
from pid_scope.core.prepare_image import IMAGE_SUFFIXES

INCLUDE, EXCLUDE = "Include", "Exclude"
CSV_COLUMNS = ["file_name", "page_no", "type", "kind", "tag", "status", "x0_pt", "y0_pt", "x1_pt", "y1_pt"]


class ExportError(ValueError):
    """The drawing cannot be exported yet (for example, Review items remain)."""


@dataclass
class ExportFiles:
    annotated_pdf: Path
    csv_all: Path
    csv_include: Path


def export_drawing(source: Path, page_no: int, items: list[FinalItem], settings: Settings,
                   out_dir: Path) -> ExportFiles:
    """Write the annotated PDF and both CSV files for one page of an uploaded file."""
    unresolved = [entry.item.id for entry in items if entry.status not in (INCLUDE, EXCLUDE)]
    if unresolved:
        raise ExportError(f"items not resolved to Include or Exclude: {unresolved}")

    document, page = _page_copy(source, page_no, settings.pdf_dpi)
    to_points = settings.pdf_dpi / 72  # pixels of the rendered page per PDF point

    # K01: only Include items are marked. K02: one colour. K04 / synthetic
    # drawings: around the symbol, with a little space so the symbol stays readable.
    for entry in items:
        if entry.status == INCLUDE:
            visible = _points(entry, to_points, settings.mark_padding_px)
            page.draw_rect(visible * page.derotation_matrix, color=settings.mark_colour,
                           width=settings.mark_width_pt)

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{source.stem}_page{page_no}"
    files = ExportFiles(out_dir / f"{stem}_annotated.pdf", out_dir / f"{stem}_all_items.csv",
                        out_dir / f"{stem}_include_items.csv")
    document.save(files.annotated_pdf, garbage=3, deflate=True)
    document.close()

    rows = [_csv_row(source.name, page_no, entry, to_points) for entry in items]
    _write_csv(files.csv_all, rows)
    _write_csv(files.csv_include, [row for row in rows if row["status"] == INCLUDE])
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


def _csv_row(file_name: str, page_no: int, entry: FinalItem, to_points: float) -> dict:
    box = entry.item.box
    return {"file_name": file_name, "page_no": page_no, "type": entry.item.item_class, "kind": entry.kind,
            "tag": entry.item.tag, "status": entry.status,
            "x0_pt": round(box.xmin / to_points, 1), "y0_pt": round(box.ymin / to_points, 1),
            "x1_pt": round(box.xmax / to_points, 1), "y1_pt": round(box.ymax / to_points, 1)}


def _write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
