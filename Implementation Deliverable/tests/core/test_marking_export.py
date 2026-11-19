"""Export of an approved drawing: annotated PDF and the CSV file."""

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


BLUE = SETTINGS.class_colours["Control Valve"]
PINK = SETTINGS.class_colours["Instrument DCS"]


def rendered(pdf_path, dpi):
    return load_pages(pdf_path, dpi, 20000)[0]


def is_mark(pixel, colour=BLUE):
    """The pixel has the mark colour (within a small rendering tolerance)."""
    return all(abs(value - 255 * part) < 40 for value, part in zip(pixel, colour, strict=True))


def mark_pixels(image, box: Box, padding: float):
    """Pixels on the four sides of a mark drawn around `box`."""
    x0, y0, x1, y1 = box.xmin - padding, box.ymin - padding, box.xmax + padding, box.ymax + padding
    mid_x, mid_y = int((x0 + x1) / 2), int((y0 + y1) / 2)
    return [image.getpixel((mid_x, int(y0))), image.getpixel((mid_x, int(y1))),
            image.getpixel((int(x0), mid_y)), image.getpixel((int(x1), mid_y))]


def test_image_upload_marks_include_items_only_coloured_by_class(tmp_path):
    source = tmp_path / "drawing.png"
    Image.new("RGB", (1000, 800), "white").save(source)
    valve_box, instrument_box, exclude_box = Box(100, 100, 200, 180), Box(300, 100, 400, 180), Box(600, 400, 700, 480)
    items = [FinalItem(Item(1, "Control Valve", valve_box), "Include"),
             FinalItem(Item(2, "Instrument DCS", instrument_box), "Include"),
             FinalItem(Item(3, "Control Valve", exclude_box), "Exclude")]
    files = export_drawing(source, 1, items, SETTINGS, tmp_path / "out", page_width_px=1000)

    page = rendered(files.annotated_pdf, SETTINGS.pdf_dpi)
    assert page.size == (1000, 800)  # same size as the image the detector read
    assert all(is_mark(p, BLUE) for p in mark_pixels(page, valve_box, SETTINGS.mark_padding_px))
    assert all(is_mark(p, PINK) for p in mark_pixels(page, instrument_box, SETTINGS.mark_padding_px))
    assert not any(is_mark(p, BLUE) for p in mark_pixels(page, exclude_box, SETTINGS.mark_padding_px))


def test_rotated_pdf_page_gets_marks_in_the_right_place(tmp_path):
    source = tmp_path / "rotated.pdf"
    document = pymupdf.open()
    document.new_page(width=600, height=400).set_rotation(90)  # stored rotated, shown upright
    document.save(source)
    original_hash = hashlib.sha256(source.read_bytes()).hexdigest()

    shown = rendered(source, SETTINGS.pdf_dpi)  # what the detector would read: 800 x 1200 pixels
    assert shown.size == (800, 1200)
    box = Box(100, 900, 300, 1000)  # near the bottom-left of the page as shown
    files = export_drawing(source, 1, [FinalItem(Item(1, "Control Valve", box), "Include")],
                           SETTINGS, tmp_path / "out", page_width_px=shown.width)

    marked = rendered(files.annotated_pdf, SETTINGS.pdf_dpi)
    assert all(is_mark(p) for p in mark_pixels(marked, box, SETTINGS.mark_padding_px))
    assert hashlib.sha256(source.read_bytes()).hexdigest() == original_hash  # upload untouched


def test_marks_land_right_when_page_image_has_another_resolution(tmp_path):
    # A huge PDF page is rendered below pdf_dpi (max_page_px cap); marks must still fit.
    source = tmp_path / "huge.pdf"
    document = pymupdf.open()
    document.new_page(width=600, height=400)
    document.save(source)
    shown = load_pages(source, SETTINGS.pdf_dpi, 900)[0]  # capped: 900 x 600 px instead of 1200 x 800
    assert shown.size == (900, 600)
    box = Box(300, 300, 450, 400)
    files = export_drawing(source, 1, [FinalItem(Item(1, "Instrument DCS", box), "Include")],
                           SETTINGS, tmp_path / "out", page_width_px=shown.width)
    marked = load_pages(files.annotated_pdf, SETTINGS.pdf_dpi, 900)[0]
    assert all(is_mark(p, PINK) for p in mark_pixels(marked, box, SETTINGS.mark_padding_px))


def test_unresolved_items_block_the_export(tmp_path):
    source = tmp_path / "drawing.png"
    Image.new("RGB", (100, 100), "white").save(source)
    items = [FinalItem(Item(7, "Control Valve", Box(10, 10, 20, 20)), "Review")]
    with pytest.raises(ExportError, match="7"):
        export_drawing(source, 1, items, SETTINGS, tmp_path / "out", page_width_px=100)


def test_csv_lists_all_items_without_coordinates(tmp_path):
    source = tmp_path / "drawing.png"
    Image.new("RGB", (400, 400), "white").save(source)
    items = [FinalItem(Item(1, "Control Valve", Box(20, 40, 60, 80), "11MBA10 AA101"), "Include"),
             FinalItem(Item(2, "Instrument DCS", Box(100, 100, 120, 110)), "Exclude")]
    files = export_drawing(source, 1, items, SETTINGS, tmp_path / "out", page_width_px=400)

    with open(files.csv) as file:
        reader = csv.DictReader(file)
        rows = list(reader)
    assert reader.fieldnames == ["file_name", "page_no", "type", "tag", "status"]
    assert [(r["type"], r["tag"], r["status"]) for r in rows] == [("Control Valve", "11MBA10 AA101", "Include"),
                                                               ("Instrument DCS", "", "Exclude")]
    assert rows[0]["file_name"] == "drawing.png" and rows[0]["page_no"] == "1"


def test_missing_page_is_an_error(tmp_path):
    source = tmp_path / "one_page.pdf"
    document = pymupdf.open()
    document.new_page()
    document.save(source)
    with pytest.raises(ExportError):
        export_drawing(source, 2, [], SETTINGS, tmp_path / "out", page_width_px=1190)
