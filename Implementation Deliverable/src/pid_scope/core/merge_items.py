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


def merge_tiles(tile_results: list[tuple[list[Item], list[tuple[int, int]]]],
                merge_iou: float) -> tuple[list[Item], list[tuple[int, int]]]:
    """Return page items with new unique ids, and connections using those ids."""
    kept: list[Item] = []
    connections: set[tuple[int, int]] = set()

    for tile_items, tile_connections in tile_results:
        local_to_page: dict[int, int] = {}
        for item in tile_items:
            duplicate = _find_duplicate(item, kept, merge_iou)
            if duplicate is None:
                new_item = Item(id=len(kept) + 1, item_class=item.item_class, box=item.box, tag=item.tag)
                kept.append(new_item)
                local_to_page[item.id] = new_item.id
            else:
                if item.box.area() > duplicate.box.area():
                    duplicate.box = item.box
                if not duplicate.tag and item.tag:
                    duplicate.tag = item.tag
                local_to_page[item.id] = duplicate.id

        # Re-number connections from tile ids to page ids. Pairs are stored
        # smallest id first, so the same connection seen in two tiles counts once.
        for a, b in tile_connections:
            page_a, page_b = local_to_page.get(a), local_to_page.get(b)
            if page_a and page_b and page_a != page_b:
                connections.add((min(page_a, page_b), max(page_a, page_b)))

    return kept, sorted(connections)


def _find_duplicate(item: Item, kept: list[Item], merge_iou: float) -> Item | None:
    for other in kept:
        if other.item_class != item.item_class:
            continue
        smaller_area = min(item.box.area(), other.box.area())
        contained = item.box.intersection(other.box) / smaller_area if smaller_area else 0.0
        if item.box.iou(other.box) >= merge_iou or contained >= CONTAINED_SHARE:
            return other
    return None
