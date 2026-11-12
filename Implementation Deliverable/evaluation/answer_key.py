"""Read the public answer-key files (.graphml) into symbols with their boxes.

Line points ("connector", "crossing"), flow arrows and the page background
are not symbols and are left out. The lines between symbols (graph edges)
are not read: connections are no longer scored (removed 2026-11-12).
"""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from pid_scope.core.models import ITEM_CLASSES, Box

GRAPHML = "{http://graphml.graphdrawing.org/xmlns}"


@dataclass
class KeySymbol:
    node_id: str
    item_class: str
    box: Box


@dataclass
class AnswerKey:
    symbols: list[KeySymbol]


def load_answer_key(path: Path) -> AnswerKey:
    root = ET.parse(path).getroot()
    key_names = {key.get("id"): key.get("attr.name") for key in root.iter(f"{GRAPHML}key")}

    symbols: list[KeySymbol] = []
    for node in root.iter(f"{GRAPHML}node"):
        values = {key_names[data.get("key")]: data.text for data in node.iter(f"{GRAPHML}data")}
        node_id, label = node.get("id"), values["label"]
        box = Box(*(float(values[name]) for name in ("xmin", "ymin", "xmax", "ymax")))
        if label in ITEM_CLASSES:
            symbols.append(KeySymbol(node_id, label, box))
    return AnswerKey(symbols)
