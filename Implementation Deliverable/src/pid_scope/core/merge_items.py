"""Step 3: join the results of all tiles into one list for the page.

Tiles overlap, so a symbol near a tile edge can be reported twice. Two items
of the same class whose boxes overlap strongly are treated as one symbol, and
the larger box is kept, because the smaller one is usually a copy cut off by
a tile edge.
"""

from pid_scope.core.models import Item

# A cut-off copy can be much smaller than the whole symbol, so plain overlap
# (IoU) may miss it. If most of the smaller box lies inside the larger one,
# it is also a duplicate.
CONTAINED_SHARE = 0.7


def merge_tiles(tile_results: list[list[Item]], merge_iou: float) -> list[Item]:
    """Return the page items with new unique ids."""
    kept: list[Item] = []

    for tile_items in tile_results:
        for item in tile_items:
            duplicate = _find_duplicate(item, kept, merge_iou)
            if duplicate is None:
                new_item = Item(id=len(kept) + 1, item_class=item.item_class, box=item.box, tag=item.tag)
                kept.append(new_item)
            else:
                if item.box.area() > duplicate.box.area():
                    duplicate.box = item.box
                if not duplicate.tag and item.tag:
                    duplicate.tag = item.tag

    return kept


def _find_duplicate(item: Item, kept: list[Item], merge_iou: float) -> Item | None:
    for other in kept:
        if other.item_class != item.item_class:
            continue
        smaller_area = min(item.box.area(), other.box.area())
        contained = item.box.intersection(other.box) / smaller_area if smaller_area else 0.0
        if item.box.iou(other.box) >= merge_iou or contained >= CONTAINED_SHARE:
            return other
    return None
