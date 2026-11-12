"""Remove symbols the model reported twice on the page.

The tile merge (merge_items.py) already joins copies of the same class seen in
two overlapping tiles. Tests on new drawings (111, 412) showed copies it
misses, which led to wrong decisions:
  - the same symbol read as two classes (a relief valve also read as a
    fitting: one copy Include, the other Exclude);
  - a cut-off copy of the same class.

When two items are copies, one is kept. The tag prefix decides which: the
copy whose class agrees with its tag prefix (config/tag_prefixes.csv) is
most likely read correctly. If that does not decide, the larger box is kept;
and if the two copies had different classes, the kept item remembers the
other class, so the criteria send it to Review (S26) instead of guessing.

Tried and dropped: treating two same-class boxes with the same tag as copies.
On drawing 91 it removed the correct box of a valve and kept a wrong one.
"""

from pid_scope.core.criteria_rules import tag_prefix
from pid_scope.core.models import Item

# Copies of the same class: as in the tile merge, a cut-off copy is mostly
# inside the whole symbol even when the plain overlap (IoU) is small.
CONTAINED_SHARE = 0.7
# Copies of different classes need a stronger overlap, so that a small
# fitting drawn right next to a valve is not taken for a copy of it.
CROSS_CLASS_IOU = 0.8


def remove_duplicates(items: list[Item], prefixes: dict[str, tuple[str, str]],
                      merge_iou: float) -> list[Item]:
    """Return the items with copies removed; ids are kept, so results stay traceable."""
    kept: list[Item] = []
    for item in sorted(items, key=lambda i: -i.box.area()):  # larger boxes first
        copy_of = next((other for other in kept if _are_copies(item, other, merge_iou)), None)
        if copy_of is None:
            kept.append(item)
            continue
        trust_item, trust_copy = _trust(item, prefixes), _trust(copy_of, prefixes)
        winner, loser = (item, copy_of) if trust_item > trust_copy else (copy_of, item)
        if winner is item:
            kept[kept.index(copy_of)] = item
        if not winner.tag and loser.tag:
            winner.tag = loser.tag
        if trust_item == trust_copy and winner.item_class != loser.item_class:
            winner.other_class = loser.item_class  # the tag cannot tell which class is right
    return sorted(kept, key=lambda i: i.id)


def _are_copies(a: Item, b: Item, merge_iou: float) -> bool:
    shared = a.box.intersection(b.box)
    if shared == 0:
        return False
    iou = a.box.iou(b.box)
    if a.item_class != b.item_class:
        return iou >= CROSS_CLASS_IOU
    smaller = min(a.box.area(), b.box.area())
    contained = shared / smaller if smaller else 0.0
    return iou >= merge_iou or contained >= CONTAINED_SHARE


def _trust(item: Item, prefixes: dict[str, tuple[str, str]]) -> int:
    """2 = tag prefix agrees with the class, 1 = no known prefix, 0 = prefix of another class."""
    prefix = tag_prefix(item.tag, prefixes)
    if not prefix:
        return 1
    return 2 if prefixes[prefix][0] == item.item_class else 0
