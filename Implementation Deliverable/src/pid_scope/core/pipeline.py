"""The main flow of the core. Read this file first.

process_page() runs the whole flow for one drawing page:
  read the symbols (model) -> remove copies (code) -> apply the criteria
  (code). The user then reviews the suggested statuses; after approval,
  marking_export.export_drawing() writes the annotated PDF and the CSV files.

Connections are not part of the flow: on the synthetic drawings no criteria
rule uses them (valves are decided by shape only), so the model is not asked
for them. The connection methods that were tested are kept in the git tag
experiments-final.
"""

import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from pid_scope.core.criteria_rules import decide_all
from pid_scope.core.merge_items import merge_tiles
from pid_scope.core.model_adapter import ModelCallError
from pid_scope.core.models import CallStats, Item, ModelSpec, ReadResult, Settings
from pid_scope.core.prepare_image import load_pages, make_tiles, resize
from pid_scope.core.read_drawing import read_tile
from pid_scope.core.remove_duplicates import remove_duplicates


def process_file(path: Path, spec: ModelSpec, settings: Settings, prompt_template: str,
                 api_key: str, prefixes: dict[str, tuple[str, str]]) -> list[ReadResult]:
    """Process every page of an uploaded file (an image has one page)."""
    pages = load_pages(path, settings.pdf_dpi)
    return [process_page(page, spec, settings, prompt_template, api_key, prefixes) for page in pages]


def process_page(page: Image.Image, spec: ModelSpec, settings: Settings, prompt_template: str,
                 api_key: str, prefixes: dict[str, tuple[str, str]]) -> ReadResult:
    """The whole flow for one page."""
    # A. The model reads the symbols: class, box and tag (steps 1-4 below).
    result = read_page(page, spec, settings, prompt_template, api_key)

    # B. Code removes symbols the model reported twice (for example once as a
    #    valve and once as a fitting), so each symbol gets one decision.
    result.items = remove_duplicates(result.items, prefixes, settings.merge_iou)

    # C. Code applies the criteria: Include, Exclude or Review, with rule IDs.
    result.decisions = decide_all(result.items, prefixes)
    return result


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
            return read_tile(tile, spec, prompt_template, api_key, settings)
        except ModelCallError as error:
            # One failed tile must not stop the page; it is recorded and reported.
            return [], CallStats(model=spec.name, seconds=0.0, error=str(error))

    with ThreadPoolExecutor(max_workers=settings.max_parallel_calls) as pool:
        tile_outputs = list(pool.map(read_one, tiles))

    # 3. Join the tiles into one page result and remove duplicates from overlaps.
    items = merge_tiles([items for items, _ in tile_outputs], settings.merge_iou)

    # 4. Move boxes back from the shrunken page to the original page size.
    back_to_original = 1 / settings.image_scale
    items = [Item(item.id, item.item_class, item.box.scaled(back_to_original), item.tag) for item in items]

    return ReadResult(
        items=items,
        calls=[stats for _, stats in tile_outputs],
        seconds=time.monotonic() - started,
    )
