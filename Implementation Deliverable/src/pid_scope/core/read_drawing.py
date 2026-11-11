"""Step 2: ask the model what symbols, tags and connections it sees in one tile.

The model only reports what it sees. It makes no Include/Exclude decision;
that is done later by the criteria rules.
"""

from pid_scope.core.model_adapter import ask_model, parse_json_reply, to_pixel_box
from pid_scope.core.models import ITEM_CLASSES, CallStats, Item, ModelSpec, Settings, Tile

BOX_INSTRUCTIONS = {
    "norm1000_xyxy": "[x_min, y_min, x_max, y_max] as whole numbers from 0 to 1000, "
                     "relative to this image's width and height (0, 0 is the top-left corner)",
    "norm1000_yxyx": "[y_min, x_min, y_max, x_max] as whole numbers from 0 to 1000, "
                     "relative to this image's height and width (0, 0 is the top-left corner)",
    "pixel_xyxy": "[x_min, y_min, x_max, y_max] in pixels of this image (0, 0 is the top-left corner)",
}


# The exact JSON shape the model must return. Sending it with the request makes
# the provider return valid JSON in this shape.
REPLY_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "class": {"type": "string", "enum": list(ITEM_CLASSES)},
                    "box": {"type": "array", "items": {"type": "number"}},
                    "tag": {"type": "string"},
                },
                "required": ["id", "class", "box", "tag"],
                "additionalProperties": False,
            },
        },
        "connections": {"type": "array", "items": {"type": "array", "items": {"type": "integer"}}},
    },
    "required": ["items", "connections"],
    "additionalProperties": False,
}


def build_prompt(template: str, box_format: str, width: int, height: int) -> str:
    """Fill the prompt file with the box format this model understands best."""
    # Plain text replacement (not str.format), so the JSON example in the
    # prompt file can keep its normal { } braces.
    return (template.replace("{box_instruction}", BOX_INSTRUCTIONS[box_format])
                    .replace("{width}", str(width))
                    .replace("{height}", str(height)))


def read_tile(tile: Tile, spec: ModelSpec, prompt_template: str, api_key: str,
              settings: Settings) -> tuple[list[Item], list[tuple[int, int]], CallStats]:
    """Read one tile. Returned boxes are already in page pixels (tile offset added)."""
    width, height = tile.image.size
    prompt = build_prompt(prompt_template, spec.box_format, width, height)
    reply_text, stats = ask_model(spec, prompt, tile.image, api_key,
                                  settings.request_timeout_seconds, settings.max_output_tokens,
                                  reply_schema=REPLY_SCHEMA)
    try:
        reply = parse_json_reply(reply_text)
    except ValueError as error:
        # A reply we cannot read counts as a failed call; the tile adds nothing.
        stats.error = f"unreadable reply: {error}"
        return [], [], stats

    items = _items_from_reply(reply, spec.box_format, tile)
    known_ids = {item.id for item in items}
    connections = [
        (int(pair[0]), int(pair[1]))
        for pair in reply.get("connections", [])
        if _is_valid_pair(pair) and int(pair[0]) in known_ids and int(pair[1]) in known_ids
    ]
    return items, connections, stats


def _items_from_reply(reply: dict, box_format: str, tile: Tile) -> list[Item]:
    width, height = tile.image.size
    items = []
    for raw in reply.get("items", []):
        try:
            item_class = str(raw["class"]).strip().lower()
            box = to_pixel_box(raw["box"], box_format, width, height)
            item_id = int(raw["id"])
        except (KeyError, TypeError, ValueError, IndexError):
            continue  # skip a malformed entry instead of failing the whole tile
        if item_class not in ITEM_CLASSES or box.area() == 0:
            continue
        page_box = box.shifted(tile.x_offset, tile.y_offset)
        items.append(Item(id=item_id, item_class=item_class, box=page_box, tag=str(raw.get("tag", "")).strip()))
    return items


def _is_valid_pair(pair) -> bool:
    try:
        return len(pair) == 2 and int(pair[0]) != int(pair[1])
    except (TypeError, ValueError):
        return False
