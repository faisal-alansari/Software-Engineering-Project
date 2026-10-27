"""KKS parsing with position-based OCR correction (Phase 3 Section 3.1 step 5)."""
import re

DIGIT_FIX = str.maketrans({"O": "0", "D": "0", "Q": "0", "I": "1", "L": "1", "S": "5", "B": "8", "Z": "2", "G": "6"})
ALPHA_FIX = str.maketrans({"0": "O", "1": "I", "5": "S", "8": "B", "2": "Z", "6": "G"})
# [total plant 1-2 digits] system 3 letters + 2 digits, equipment unit 2 letters + 3 digits,
# optional component code (e.g. -M01, KP01)
SHAPE = [("D", 0, 2), ("A", 3, 3), ("D", 2, 2), ("A", 2, 2), ("D", 3, 3)]
KKS_RE = re.compile(r"^(\d{0,2})([A-Z]{3})(\d{2})([A-Z]{2})(\d{3})(?:-?([A-Z]{1,2}\d{2,3}))?$")

UNIT_GROUP = {
    "AA": "valve", "AP": "pump", "AC": "heat_exchanger", "AT": "filter", "BB": "tank",
    "AH": "heater", "AN": "fan_compressor", "AM": "mixer", "AE": "drive", "AV": "burner",
    "GA": "terminal_box", "GH": "terminal_box",
}
MAJOR = {"pump", "heat_exchanger", "filter", "tank", "heater", "fan_compressor"}


def _fix(chunk, kind):
    return chunk.translate(DIGIT_FIX if kind == "D" else ALPHA_FIX)


def parse(text):
    t = re.sub(r"[\s.]", "", text.upper())
    m = KKS_RE.match(t)
    if not m:
        # try position-based correction on the fixed-length core (system..equipment number)
        core = re.match(r"^([0-9OIDQLSBZG]{0,2})([A-Z0-9]{3})([A-Z0-9]{2})([A-Z0-9]{2})([A-Z0-9]{3})(-?[A-Z0-9]{3,4})?$", t)
        if not core:
            return None
        parts = [_fix(core.group(1), "D"), _fix(core.group(2), "A"), _fix(core.group(3), "D"),
                 _fix(core.group(4), "A"), _fix(core.group(5), "D")]
        t = "".join(parts) + (core.group(6) or "")
        m = KKS_RE.match(t)
        if not m:
            return None
    unit = m.group(4)
    group = UNIT_GROUP.get(unit) or ("instrument" if unit.startswith("C") else "other")
    return {"kks": t, "system": m.group(2), "unit": unit, "group": group,
            "component": m.group(6)}


UNIT_ONLY_RE = re.compile(r"^([A-Z0-9]{2})([0-9OIDQLSBZG]{3})$")


def parse_unit(text):
    """Equipment-unit part alone (e.g. 2 letters + 3 digits), as written on ST drawings where the
    system code is not repeated at every item. Used only to type marks, never as a full KKS."""
    m = UNIT_ONLY_RE.match(re.sub(r"[\s.]", "", text.upper()))
    if not m or not any(c.isalpha() for c in m.group(1)):
        return None
    unit = _fix(m.group(1), "A")
    if not unit.isalpha():
        return None
    group = UNIT_GROUP.get(unit) or ("instrument" if unit.startswith("C") else "other")
    return {"unit": unit, "group": group}
