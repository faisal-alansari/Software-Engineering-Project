"""Step 4: find which symbols are joined by lines.

The symbols are already known (from the reading step, or from an answer key
in tests). Each one is marked on the drawing with a box and a number, and the
model is asked only which numbers are joined by a line. It no longer has to
find symbols, so it can focus on following lines.

The model lists line networks (all symbols one branching line touches), not
pairs. Code then turns each network into pairs. A network of 8 symbols is 8
numbers for the model instead of 28 pairs, which is easier to get right and
gives shorter, cheaper replies.

Bigger pieces are used here than for reading symbols, so that most lines are
seen whole inside one piece. The numbers are the same on every piece, so a
line seen in two pieces is still counted once.
"""

from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

from pid_scope.core.model_adapter import ModelCallError, ask_model, parse_json_reply
from pid_scope.core.models import CallStats, Item, ModelSpec, Settings, Tile
from pid_scope.core.prepare_image import make_tiles, resize

MARK_COLOUR = (220, 0, 0)

REPLY_SCHEMA = {
    "type": "object",
    "properties": {
        "networks": {"type": "array", "items": {"type": "array", "items": {"type": "integer"}}},
    },
    "required": ["networks"],
    "additionalProperties": False,
}


def draw_numbered_marks(page: Image.Image, items: list[Item]) -> Image.Image:
    """Return a copy of the page with a box and a number label on every item."""
    marked = page.copy()
    draw = ImageDraw.Draw(marked)
    # Label size follows the page size, so numbers stay readable after shrinking.
    font = ImageFont.load_default(size=max(14, page.width // 200))
    line_width = max(2, page.width // 2000)
    for item in items:
        b = item.box
        draw.rectangle((b.xmin, b.ymin, b.xmax, b.ymax), outline=MARK_COLOUR, width=line_width)
        label = str(item.id)
        left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
        # Put the label just above the box's top-left corner, on a white patch
        # so it can be read even on top of lines.
        x, y = b.xmin, max(0, b.ymin - (bottom - top) - 4)
        draw.rectangle((x - 1, y - 1, x + right - left + 3, y + bottom - top + 3), fill="white",
                       outline=MARK_COLOUR)
        draw.text((x + 1 - left, y + 1 - top), label, fill=MARK_COLOUR, font=font)
    return marked


def find_connections(page: Image.Image, items: list[Item], spec: ModelSpec, settings: Settings,
                     prompt_template: str, api_key: str) -> tuple[list[tuple[int, int]], list[CallStats]]:
    """Return the joined item pairs (smaller id first) and the stats of every model call."""
    scale = settings.connection_scale
    marked = resize(draw_numbered_marks(page, items), scale)
    tiles = make_tiles(marked, settings.connection_tile_size, settings.connection_tile_overlap)

    def read_one(tile: Tile):
        visible = _items_in_tile(items, tile, scale)
        if len(visible) < 2:
            return set(), None  # nothing to connect in this piece; no call needed
        prompt = (prompt_template.replace("{numbers}", ", ".join(str(i) for i in sorted(visible)))
                                 .replace("{width}", str(tile.image.width))
                                 .replace("{height}", str(tile.image.height)))
        try:
            text, stats = ask_model(spec, prompt, tile.image, api_key, settings.request_timeout_seconds,
                                    settings.max_output_tokens, reply_schema=REPLY_SCHEMA)
        except ModelCallError as error:
            return set(), CallStats(model=spec.name, seconds=0.0, error=str(error))
        try:
            networks = parse_json_reply(text).get("networks", [])
        except ValueError as error:
            stats.error = f"unreadable reply: {error}"
            return set(), stats
        return networks_to_pairs(networks, visible), stats

    with ThreadPoolExecutor(max_workers=settings.max_parallel_calls) as pool:
        outputs = list(pool.map(read_one, tiles))

    connections = set().union(*(found for found, _ in outputs)) if outputs else set()
    calls = [stats for _, stats in outputs if stats is not None]
    return sorted(connections), calls


def networks_to_pairs(networks: list, visible: set[int]) -> set[tuple[int, int]]:
    """Every two symbols on the same line network are connected (smaller id first).

    Numbers not visible in the piece are dropped, so a misread number cannot
    create a connection to a symbol the model never saw.
    """
    pairs = set()
    for network in networks:
        if not isinstance(network, list):
            continue
        members = sorted({n for n in network if isinstance(n, int) and n in visible})
        for i, a in enumerate(members):
            for b in members[i + 1:]:
                pairs.add((a, b))
    return pairs


def _items_in_tile(items: list[Item], tile: Tile, scale: float) -> set[int]:
    """Ids of items whose centre lies inside the piece (positions scaled like the image)."""
    x0, y0 = tile.x_offset, tile.y_offset
    x1, y1 = x0 + tile.image.width, y0 + tile.image.height
    visible = set()
    for item in items:
        cx = (item.box.xmin + item.box.xmax) / 2 * scale
        cy = (item.box.ymin + item.box.ymax) / 2 * scale
        if x0 <= cx < x1 and y0 <= cy < y1:
            visible.add(item.id)
    return visible
