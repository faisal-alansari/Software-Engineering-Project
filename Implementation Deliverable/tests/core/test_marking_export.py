"""Export of an approved drawing: annotated PDF and the two CSV files."""

import csv
import hashlib
from dataclasses import replace

import pymupdf
import pytest
from PIL import Image

from pid_scope.config import load_settings
from pid_scope.core.marking_export import ExportError, export_drawing
from pid_scope.core.models import Box, FinalItem, Item
from pid_scope.core.prepare_image import load_pages

SETTINGS = replace(load_settings(), pdf_dpi=144)  # 2 pixels per PDF point


def rendered(pdf_path, dpi):
    return load_pages(pdf_path, dpi)[0]


def is_mark(pixel):
    r, g, b = pixel
    return r > 150 and g < 90 and b < 90


def mark_pixels(image, box: Box, padding: float):
    """Pixels on the four sides of a mark drawn around `box`."""
    x0, y0, x1, y1 = box.xmin - padding, box.ymin - padding, box.xmax + padding, box.ymax + padding
    mid_x, mid_y = int((x0 + x1) / 2), int((y0 + y1) / 2)
    return [image.getpixel((mid_x, int(y0))), image.getpixel((mid_x, int(y1))),
            image.getpixel((int(x0), mid_y)), image.getpixel((int(x1), mid_y))]


def test_image_upload_marks_include_items_only(tmp_path):
    source = tmp_path / "drawing.png"
    Image.new("RGB", (1000, 800), "white").save(source)
    include_box, exclude_box = Box(100, 100, 200, 180), Box(600, 400, 700, 480)
    items = [FinalItem(Item(1, "valve", include_box, "GH-1"), "Include", "bowtie_open"),
             FinalItem(Item(2, "valve", exclude_box, "KL-2"), "Exclude", "check_z")]
    files = export_drawing(source, 1, items, SETTINGS, tmp_path / "out")

    page = rendered(files.annotated_pdf, SETTINGS.pdf_dpi)
    assert page.size == (1000, 800)  # same size as the image the model read
    assert all(is_mark(p) for p in mark_pixels(page, include_box, SETTINGS.mark_padding_px))
    assert not any(is_mark(p) for p in mark_pixels(page, exclude_box, SETTINGS.mark_padding_px))


def test_rotated_pdf_page_gets_marks_in_the_right_place(tmp_path):
    source = tmp_path / "rotated.pdf"
    document = pymupdf.open()
    document.new_page(width=600, height=400).set_rotation(90)  # stored rotated, shown upright
    document.save(source)
    original_hash = hashlib.sha256(source.read_bytes()).hexdigest()

    shown = rendered(source, SETTINGS.pdf_dpi)  # what the model would read: 800 x 1200 pixels
    assert shown.size == (800, 1200)
    box = Box(100, 900, 300, 1000)  # near the bottom-left of the page as shown
    files = export_drawing(source, 1, [FinalItem(Item(1, "valve", box, "CV-1"), "Include")],
                           SETTINGS, tmp_path / "out")

    marked = rendered(files.annotated_pdf, SETTINGS.pdf_dpi)
    assert all(is_mark(p) for p in mark_pixels(marked, box, SETTINGS.mark_padding_px))
    assert hashlib.sha256(source.read_bytes()).hexdigest() == original_hash  # upload untouched


def test_review_items_block_the_export(tmp_path):
    source = tmp_path / "drawing.png"
    Image.new("RGB", (100, 100), "white").save(source)
    items = [FinalItem(Item(7, "general", Box(10, 10, 20, 20), "CS-1"), "Review")]
    with pytest.raises(ExportError, match="7"):
        export_drawing(source, 1, items, SETTINGS, tmp_path / "out")


def test_csv_files_list_all_items_and_include_items(tmp_path):
    source = tmp_path / "drawing.png"
    Image.new("RGB", (400, 400), "white").save(source)
    items = [FinalItem(Item(1, "valve", Box(20, 40, 60, 80), "CV-1"), "Include", "control_diaphragm"),
             FinalItem(Item(2, "general", Box(100, 100, 120, 110)), "Exclude", "")]
    files = export_drawing(source, 1, items, SETTINGS, tmp_path / "out")

    all_rows = list(csv.DictReader(open(files.csv_all)))
    include_rows = list(csv.DictReader(open(files.csv_include)))
    assert [r["status"] for r in all_rows] == ["Include", "Exclude"]
    assert [r["tag"] for r in include_rows] == ["CV-1"]
    # 144 dpi: 2 pixels per point.
    assert (include_rows[0]["x0_pt"], include_rows[0]["y1_pt"]) == ("10.0", "40.0")
    assert include_rows[0]["kind"] == "control_diaphragm" and include_rows[0]["file_name"] == "drawing.png"


def test_missing_page_is_an_error(tmp_path):
    source = tmp_path / "one_page.pdf"
    document = pymupdf.open()
    document.new_page()
    document.save(source)
    with pytest.raises(ExportError):
        export_drawing(source, 2, [], SETTINGS, tmp_path / "out")
