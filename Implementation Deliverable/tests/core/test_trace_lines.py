"""Offline tests for line tracing by code, on small hand-drawn images."""

from PIL import Image, ImageDraw

from pid_scope.core.models import Box, Item
from pid_scope.core.trace_lines import networks_to_pairs, trace_connections


def blank():
    return Image.new("RGB", (600, 400), "white")


def symbol(draw, item_id, x, y):
    """A 30 x 30 symbol centred at (x, y)."""
    draw.rectangle((x - 15, y - 15, x + 15, y + 15), outline="black", width=3)
    return Item(item_id, "valve", Box(x - 15, y - 15, x + 15, y + 15))


def pairs(page, items):
    return networks_to_pairs(trace_connections(page, items))


def test_straight_line_joins_two_symbols():
    page = blank()
    draw = ImageDraw.Draw(page)
    items = [symbol(draw, 1, 50, 100), symbol(draw, 2, 300, 100)]
    draw.line((65, 100, 285, 100), fill="black", width=3)
    assert pairs(page, items) == [(1, 2)]


def test_t_junction_joins_all_three_symbols():
    page = blank()
    draw = ImageDraw.Draw(page)
    items = [symbol(draw, 1, 50, 100), symbol(draw, 2, 400, 100), symbol(draw, 3, 200, 300)]
    draw.line((65, 100, 385, 100), fill="black", width=3)
    draw.line((200, 100, 200, 285), fill="black", width=3)  # branch down from the pipe
    assert pairs(page, items) == [(1, 2), (1, 3), (2, 3)]


def test_crossing_pipes_stay_separate():
    page = blank()
    draw = ImageDraw.Draw(page)
    items = [symbol(draw, 1, 50, 200), symbol(draw, 2, 450, 200),
             symbol(draw, 3, 250, 40), symbol(draw, 4, 250, 360)]
    draw.line((65, 200, 435, 200), fill="black", width=3)
    draw.line((250, 55, 250, 345), fill="black", width=3)
    assert pairs(page, items) == [(1, 2), (3, 4)]


def test_dashed_line_is_followed():
    page = blank()
    draw = ImageDraw.Draw(page)
    items = [symbol(draw, 1, 50, 100), symbol(draw, 2, 400, 100)]
    for x in range(65, 385, 24):  # 15 px dashes with 9 px gaps
        draw.line((x, 100, min(x + 15, 385), 100), fill="black", width=3)
    assert pairs(page, items) == [(1, 2)]


def test_line_does_not_pass_through_a_symbol():
    page = blank()
    draw = ImageDraw.Draw(page)
    items = [symbol(draw, 1, 50, 100), symbol(draw, 2, 200, 100), symbol(draw, 3, 350, 100)]
    draw.line((65, 100, 335, 100), fill="black", width=3)  # one line drawn straight through symbol 2
    assert pairs(page, items) == [(1, 2), (2, 3)]
