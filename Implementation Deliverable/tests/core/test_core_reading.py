"""Offline tests for the core reading steps (no model calls)."""

import pytest
from PIL import Image

from pid_scope.core.connections import _items_in_tile, draw_numbered_marks, networks_to_pairs
from pid_scope.core.merge_items import merge_tiles
from pid_scope.core.model_adapter import parse_json_reply, to_pixel_box
from pid_scope.core.models import Box, Item, Tile
from pid_scope.core.prepare_image import UnsupportedFileError, load_pages, make_tiles, resize
from pid_scope.core.read_drawing import build_prompt


def test_iou_identical_and_separate_boxes():
    box = Box(0, 0, 10, 10)
    assert box.iou(Box(0, 0, 10, 10)) == 1.0
    assert box.iou(Box(20, 20, 30, 30)) == 0.0
    assert box.iou(Box(5, 0, 15, 10)) == pytest.approx(50 / 150)


def test_tiles_cover_whole_page_and_stay_inside_it():
    page = Image.new("RGB", (3000, 2000), "white")
    tiles = make_tiles(page, tile_size=1000, overlap=100)
    covered = set()
    for tile in tiles:
        assert tile.x_offset + tile.image.width <= 3000
        assert tile.y_offset + tile.image.height <= 2000
        covered |= {(x, y) for x in range(tile.x_offset, tile.x_offset + tile.image.width, 50)
                    for y in range(tile.y_offset, tile.y_offset + tile.image.height, 50)}
    every_point = {(x, y) for x in range(0, 3000, 50) for y in range(0, 2000, 50)}
    assert every_point <= covered


def test_small_page_is_one_tile():
    tiles = make_tiles(Image.new("RGB", (800, 600)), tile_size=1536, overlap=192)
    assert len(tiles) == 1 and tiles[0].image.size == (800, 600)


def test_resize_halves_size():
    assert resize(Image.new("RGB", (1000, 400)), 0.5).size == (500, 200)


def test_unsupported_file_type_is_rejected(tmp_path):
    bad = tmp_path / "drawing.txt"
    bad.write_text("not a drawing")
    with pytest.raises(UnsupportedFileError):
        load_pages(bad, pdf_dpi=200)


def test_box_formats_convert_to_the_same_pixels():
    # A box at x 100-300, y 50-150 on a 1000 x 500 image, in each model format.
    expected = Box(100, 50, 300, 150)
    assert to_pixel_box([100, 100, 300, 300], "norm1000_xyxy", 1000, 500) == expected
    assert to_pixel_box([100, 100, 300, 300], "norm1000_yxyx", 1000, 500) == expected
    # Same numbers, different meaning: in yxyx the first value is y.
    assert to_pixel_box([100, 200, 300, 400], "norm1000_yxyx", 1000, 500) == Box(200, 50, 400, 150)
    assert to_pixel_box([100, 50, 300, 150], "pixel_xyxy", 1000, 500) == expected


def test_swapped_and_out_of_range_corners_are_fixed():
    assert to_pixel_box([300, 600, 100, 50], "pixel_xyxy", 1000, 500) == Box(100, 50, 300, 500)


def test_json_reply_with_fences_and_extra_text():
    reply = 'Here you go:\n```json\n{"items": [], "connections": []}\n```'
    assert parse_json_reply(reply) == {"items": [], "connections": []}


def test_json_reply_with_extra_data_after_the_object():
    reply = '{"items": [], "connections": []}\n{"items": []} Note: done.'
    assert parse_json_reply(reply) == {"items": [], "connections": []}


def test_prompt_keeps_json_braces_and_fills_placeholders():
    prompt = build_prompt('size {width}x{height}, box {box_instruction}, {"items": []}', "pixel_xyxy", 640, 480)
    assert "640x480" in prompt and '{"items": []}' in prompt and "{box_instruction}" not in prompt


def test_numbered_marks_keep_page_size_and_draw_on_a_copy():
    page = Image.new("RGB", (2000, 1000), "white")
    marked = draw_numbered_marks(page, [Item(7, "valve", Box(100, 100, 140, 140))])
    assert marked.size == page.size
    assert page.getpixel((100, 120)) == (255, 255, 255)  # original untouched
    assert marked.getpixel((100, 120)) != (255, 255, 255)  # box drawn on the copy


def test_only_items_centred_in_a_piece_are_listed_for_it():
    tile = Tile(image=Image.new("RGB", (100, 100)), x_offset=100, y_offset=0)
    items = [Item(1, "valve", Box(220, 20, 260, 60)),   # centre 240,40 -> 120,20 at half size: inside
             Item(2, "valve", Box(20, 20, 60, 60))]     # centre 40,40 -> 20,20: outside
    assert _items_in_tile(items, tile, scale=0.5) == {1}


def test_networks_become_all_pairs_of_visible_symbols():
    pairs = networks_to_pairs([[3, 1, 2], [2, 9], [5], "bad"], visible={1, 2, 3, 5})
    assert pairs == {(1, 2), (1, 3), (2, 3)}  # 9 is not visible; [5] alone has no pair


def test_merge_removes_tile_overlap_duplicates_and_renumbers_connections():
    tile_a = ([Item(1, "valve", Box(0, 0, 10, 10)), Item(2, "pump", Box(50, 50, 80, 80))], [(1, 2)])
    # The same valve seen again from a neighbouring tile, cut off at the tile edge.
    tile_b = ([Item(1, "valve", Box(2, 0, 10, 10), tag="V-1"), Item(2, "tank", Box(200, 200, 260, 260))], [(1, 2)])
    items, connections = merge_tiles([tile_a, tile_b], merge_iou=0.5)
    assert [item.item_class for item in items] == ["valve", "pump", "tank"]
    assert items[0].tag == "V-1" and items[0].box == Box(0, 0, 10, 10)
    assert connections == [(1, 2), (1, 3)]
