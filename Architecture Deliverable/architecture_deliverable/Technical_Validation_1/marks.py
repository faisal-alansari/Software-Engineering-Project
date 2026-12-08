"""Marks of the annotated copies, typed by the KKS read inside them, and the preregistered
matching rule: a mark counts as detected when a detection's box centre lies inside the mark box
expanded by 50% of its longer side (sensitivity at 25% and 100%)."""
import json

from common import DATA
from kks import MAJOR, parse_unit

VALVE_TYPES = {"manual_valve", "actuated_valve", "check_valve"}
INSTRUMENT_TYPES = {"field_instrument", "panel_instrument"}
MAJOR_TYPES = {"pump", "tank", "heater", "heat_exchanger", "filter", "motor"}


def expand(b, frac):
    m = frac * max(b[2] - b[0], b[3] - b[1])
    return [b[0] - m, b[1] - m, b[2] + m, b[3] + m]


def centre_in(det_box, area):
    cx, cy = (det_box[0] + det_box[2]) / 2, (det_box[1] + det_box[3]) / 2
    return area[0] <= cx <= area[2] and area[1] <= cy <= area[3]


def typed_marks(rid, engine):
    marks = json.load(open(DATA / "marks" / f"{rid}.json"))["marks"]
    toks = json.load(open(DATA / "ocr" / f"{engine}_{rid}.json"))["ocr"]
    kks_toks = [t for t in toks if t.get("kks")]
    unit_toks = [(t, parse_unit(t["text"])) for t in toks if not t.get("kks")]
    unit_toks = [(t, u) for t, u in unit_toks if u]
    for m in marks:
        inside = [t for t in kks_toks if centre_in(t["bbox_px"], m["bbox_px"])]
        groups = [t["kks"]["group"] for t in inside]
        groups += [u["group"] for t, u in unit_toks if centre_in(t["bbox_px"], m["bbox_px"])]
        m["kks_inside"] = len(inside)
        m["kks_near_50"] = sum(centre_in(t["bbox_px"], expand(m["bbox_px"], 0.5)) for t in kks_toks)
        m["kks_near_100"] = sum(centre_in(t["bbox_px"], expand(m["bbox_px"], 1.0)) for t in kks_toks)
        g = next((g for g in groups if g != "other"), groups[0] if groups else None)
        m["group"] = ("major" if g in MAJOR else g) if g else "untyped"
    return marks
