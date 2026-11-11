"""The main flow of the core. Read this file first.

Current stage (model testing): the pipeline reads a drawing and returns the
symbols, their boxes, tags and connections. Later steps (criteria rules,
escalation of uncertain items, marking and export) will be added here as
further steps once the model is chosen.
"""

import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from pid_scope.core.merge_items import merge_tiles
from pid_scope.core.model_adapter import ModelCallError
from pid_scope.core.models import CallStats, Item, ModelSpec, ReadResult, Settings
from pid_scope.core.prepare_image import load_pages, make_tiles, resize
from pid_scope.core.read_drawing import read_tile


def read_file(path: Path, spec: ModelSpec, settings: Settings, prompt_template: str,
              api_key: str) -> list[ReadResult]:
    """Read every page of an uploaded file (an image has one page)."""
    pages = load_pages(path, settings.pdf_dpi)
    return [read_page(page, spec, settings, prompt_template, api_key) for page in pages]


def read_page(page: Image.Image, spec: ModelSpec, settings: Settings, prompt_template: str,
              api_key: str) -> ReadResult:
    """Read one page. Boxes in the result are in the page's original pixels."""
    started = time.monotonic()

    # 1. Shrink the page and cut it into overlapping tiles.
    small_page = resize(page, settings.image_scale)
    tiles = make_tiles(small_page, settings.tile_size, settings.tile_overlap)

    # 2. Ask the model about every tile at the same time, to keep the wait short.
    def read_one(tile):
        try:
            items, connections, stats = read_tile(tile, spec, prompt_template, api_key, settings)
        except ModelCallError as error:
            # One failed tile must not stop the page; it is recorded and reported.
            return [], [], CallStats(model=spec.name, seconds=0.0, error=str(error))
        return items, connections, stats

    with ThreadPoolExecutor(max_workers=settings.max_parallel_calls) as pool:
        tile_outputs = list(pool.map(read_one, tiles))

    # 3. Join the tiles into one page result and remove duplicates from overlaps.
    items, connections = merge_tiles([(items, conns) for items, conns, _ in tile_outputs], settings.merge_iou)

    # 4. Move boxes back from the shrunken page to the original page size.
    back_to_original = 1 / settings.image_scale
    items = [Item(item.id, item.item_class, item.box.scaled(back_to_original), item.tag) for item in items]

    return ReadResult(
        items=items,
        connections=connections,
        calls=[stats for _, _, stats in tile_outputs],
        seconds=time.monotonic() - started,
    )
