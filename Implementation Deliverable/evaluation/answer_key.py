"""Read the public answer-key files (.graphml) into symbols and connections.

In the answer key, lines run through small helper points ("connector",
"crossing") and flow arrows. These are not symbols, so a connection is
counted between two symbols when a line path joins them through helper
points only.

A "crossing" point with four lines is usually two pipes drawn across each
other without being joined. There the walk only continues straight across,
to the line on the opposite side, and does not turn into the other pipe.
"""

import xml.etree.ElementTree as ET
from collections import defaultdict, deque
from dataclasses import dataclass
from pathlib import Path

from pid_scope.core.models import ITEM_CLASSES, Box

GRAPHML = "{http://graphml.graphdrawing.org/xmlns}"
PASS_THROUGH = {"connector", "crossing", "arrow"}  # points on a line, not symbols


@dataclass
class KeySymbol:
    node_id: str
    item_class: str
    box: Box


@dataclass
class AnswerKey:
    symbols: list[KeySymbol]
    connections: set[frozenset[str]]  # pairs of node ids


def load_answer_key(path: Path) -> AnswerKey:
    root = ET.parse(path).getroot()
    key_names = {key.get("id"): key.get("attr.name") for key in root.iter(f"{GRAPHML}key")}

    labels: dict[str, str] = {}
    centres: dict[str, tuple[float, float]] = {}
    symbols: list[KeySymbol] = []
    for node in root.iter(f"{GRAPHML}node"):
        values = {key_names[data.get("key")]: data.text for data in node.iter(f"{GRAPHML}data")}
        node_id, label = node.get("id"), values["label"]
        box = Box(*(float(values[name]) for name in ("xmin", "ymin", "xmax", "ymax")))
        labels[node_id] = label
        centres[node_id] = ((box.xmin + box.xmax) / 2, (box.ymin + box.ymax) / 2)
        if label in ITEM_CLASSES:
            symbols.append(KeySymbol(node_id, label, box))

    neighbours: dict[str, set[str]] = defaultdict(set)
    for edge in root.iter(f"{GRAPHML}edge"):
        a, b = edge.get("source"), edge.get("target")
        neighbours[a].add(b)
        neighbours[b].add(a)

    connections = set()
    for symbol in symbols:
        for reached in _symbols_reached(symbol.node_id, neighbours, labels, centres):
            connections.add(frozenset((symbol.node_id, reached)))
    return AnswerKey(symbols, connections)


def _symbols_reached(start: str, neighbours: dict[str, set[str]], labels: dict[str, str],
                     centres: dict[str, tuple[float, float]]) -> set[str]:
    """Walk along lines from one symbol, passing helper points, stopping at the next symbols."""
    reached = set()
    seen = {(None, start)}
    queue = deque([(None, start)])  # (point we came from, current point)
    while queue:
        came_from, here = queue.popleft()
        next_points = neighbours[here]
        if came_from is not None and labels.get(here) == "crossing" and len(next_points) == 4:
            next_points = {_straight_across(came_from, here, next_points, centres)}
        for nxt in next_points:
            if nxt == came_from or (here, nxt) in seen:
                continue
            seen.add((here, nxt))
            if labels.get(nxt) in PASS_THROUGH:
                queue.append((here, nxt))
            elif labels.get(nxt) in ITEM_CLASSES and nxt != start:
                reached.add(nxt)
    return reached


def _straight_across(came_from: str, here: str, options: set[str],
                     centres: dict[str, tuple[float, float]]) -> str:
    """Pick the neighbour that continues in the same direction we arrived from."""
    (fx, fy), (hx, hy) = centres[came_from], centres[here]
    in_dx, in_dy = hx - fx, hy - fy

    def straightness(point: str) -> float:
        px, py = centres[point]
        out_dx, out_dy = px - hx, py - hy
        length = ((in_dx ** 2 + in_dy ** 2) * (out_dx ** 2 + out_dy ** 2)) ** 0.5
        return (in_dx * out_dx + in_dy * out_dy) / length if length else -1.0

    return max((p for p in options if p != came_from), key=straightness)
