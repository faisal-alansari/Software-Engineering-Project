"""Compare what a model found with the answer key.

A found item matches a real symbol when their boxes overlap by at least 50%
(IoU >= 0.5). Matching is one-to-one: the best-overlapping pairs are matched
first. The class is not needed for a match; class accuracy is measured
separately on the matched pairs.
"""

from dataclasses import dataclass, field

from evaluation.answer_key import AnswerKey
from pid_scope.core.models import ITEM_CLASSES, Item

MATCH_IOU = 0.5


@dataclass
class PageCounts:
    """Raw counts for one page. Pages are added up before computing rates."""

    key_symbols: int = 0
    found_items: int = 0
    matched: int = 0
    matched_same_class: int = 0
    iou_sum: float = 0.0
    key_connections: int = 0
    found_connections: int = 0
    correct_connections: int = 0
    key_by_class: dict = field(default_factory=lambda: {c: 0 for c in ITEM_CLASSES})
    matched_by_class: dict = field(default_factory=lambda: {c: 0 for c in ITEM_CLASSES})

    def add(self, other: "PageCounts") -> None:
        for name in ("key_symbols", "found_items", "matched", "matched_same_class", "iou_sum",
                     "key_connections", "found_connections", "correct_connections"):
            setattr(self, name, getattr(self, name) + getattr(other, name))
        for item_class in ITEM_CLASSES:
            self.key_by_class[item_class] += other.key_by_class[item_class]
            self.matched_by_class[item_class] += other.matched_by_class[item_class]


def match_items(found: list[Item], key: AnswerKey) -> dict[int, str]:
    """Return {found item id: answer-key node id} for matched pairs."""
    candidates = [
        (item.box.iou(symbol.box), item.id, symbol.node_id)
        for item in found
        for symbol in key.symbols
        if item.box.iou(symbol.box) >= MATCH_IOU
    ]
    candidates.sort(reverse=True)
    matches, used = {}, set()
    for _, item_id, node_id in candidates:
        if item_id not in matches and node_id not in used:
            matches[item_id] = node_id
            used.add(node_id)
    return matches


def count_page(found: list[Item], connections: list[tuple[int, int]], key: AnswerKey) -> PageCounts:
    matches = match_items(found, key)
    key_class = {symbol.node_id: symbol.item_class for symbol in key.symbols}
    key_box = {symbol.node_id: symbol.box for symbol in key.symbols}
    counts = PageCounts(key_symbols=len(key.symbols), found_items=len(found), matched=len(matches),
                        key_connections=len(key.connections), found_connections=len(connections))
    for symbol in key.symbols:
        counts.key_by_class[symbol.item_class] += 1
    for item in found:
        node_id = matches.get(item.id)
        if node_id is None:
            continue
        counts.matched_by_class[key_class[node_id]] += 1
        counts.matched_same_class += item.item_class == key_class[node_id]
        counts.iou_sum += item.box.iou(key_box[node_id])
    # A found connection is correct when both ends matched real symbols that the key connects.
    for a, b in connections:
        if a in matches and b in matches and frozenset((matches[a], matches[b])) in key.connections:
            counts.correct_connections += 1
    return counts


def rates(counts: PageCounts) -> dict[str, float]:
    def share(part, whole):
        return part / whole if whole else 0.0
    result = {
        "symbol_recall": share(counts.matched, counts.key_symbols),
        "symbol_precision": share(counts.matched, counts.found_items),
        "class_accuracy": share(counts.matched_same_class, counts.matched),
        "mean_iou": share(counts.iou_sum, counts.matched),
        "connection_recall": share(counts.correct_connections, counts.key_connections),
        "connection_precision": share(counts.correct_connections, counts.found_connections),
    }
    for item_class in ITEM_CLASSES:
        if counts.key_by_class[item_class]:
            result[f"recall_{item_class}"] = share(counts.matched_by_class[item_class], counts.key_by_class[item_class])
    return result
