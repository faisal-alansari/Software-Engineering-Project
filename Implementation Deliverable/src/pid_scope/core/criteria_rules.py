"""Apply the equipment-selection criteria: each item gets Include, Exclude or Review.

Read this file side by side with `equipment_selection_criteria_final.md`.
Every decision names its rule IDs (S01, S18, ...). The model only reports what
it sees (class, box, tag); this code makes the decision, so the same drawing
always gives the same result and every result can be explained.

What the reading step gives, and what the rules use:
  - class (from the symbol shape, read by the model): valve, instrumentation,
    general, pump, tank or inlet/outlet;
  - tag text: its prefix is looked up in config/tag_prefixes.csv to get the
    kind inside the class (valve kind, instrument bubble type) - Section 3.

Rules that need facts the reading step does not give on the synthetic
drawings (S02, S03, S05, S07, S08, S10-S17, S22, S24) are not applied here;
the criteria mark them "Not tested on synthetic drawings".
"""

import re

from pid_scope.core.models import Decision, Item

INCLUDE, EXCLUDE, REVIEW = "Include", "Exclude", "Review"

# Valve kind -> status (criteria Section 4.4, synthetic drawings: shape only).
# Every valve counts as on the main process path, because the synthetic layout
# shows no valve function (drain, vent, bypass, instrument isolation).
VALVE_RULES = {
    "circle_x": (INCLUDE, "S19", "relief valve"),
    "bars_filled_circle": (INCLUDE, "S19", "relief valve"),
    "check_z": (EXCLUDE, "S18", "check valve"),
    "control_diaphragm": (INCLUDE, "S20", "valve with an actuator"),
}
OTHER_VALVE = (INCLUDE, "S21", "manual valve, counted as on the main process path")

# Instrument kind -> status (criteria Section 4.3: decided by bubble type).
INSTRUMENT_RULES = {
    "plain_circle": (INCLUDE, "S06", "field-mounted instrument"),
    "restriction_orifice": (EXCLUDE, "S23", "restriction orifice, not a measuring device"),
    "single_line": (EXCLUDE, "S09", "shown in the control room, not a field device"),
    "double_line": (EXCLUDE, "S09", "shown on an auxiliary panel, not a field device"),
    "circle_in_square": (EXCLUDE, "S09", "DCS shared display, not a field device"),
    "plain_square": (REVIEW, "S27", "square bubble with no clear meaning"),
    "lg_box": (REVIEW, "S27", "LG box with no clear meaning"),
}

# Tagged general items (criteria Section 4.5): the meaning is unclear, so a person decides.
GENERAL_TAGGED = {
    "op_triangle": (REVIEW, "S27", "triangle with a bar: could be an orifice plate or other item"),
    "cs_zigzag": (REVIEW, "S27", "zigzag box: could be a heater or heat tracing"),
}

MAJOR_EQUIPMENT = {"pump", "tank"}


def tag_prefix(tag: str, prefixes: dict[str, tuple[str, str]]) -> str:
    """The first letter group in the tag that is a known prefix, or "".

    All letter groups are searched, because some tags do not start with the
    prefix (e.g. "175 LG-10 917"). Pipe sizes such as 6"x4" and notes such as
    "INS (-20°C)" contain no known prefix, so they do not count as tags.
    """
    for letters in re.findall(r"[A-Z]+", tag.upper()):
        if letters in prefixes:
            return letters
    return ""


def decide(item: Item, prefixes: dict[str, tuple[str, str]]) -> Decision:
    """Decision sequence of criteria Section 5, for one item."""
    tag = item.tag.strip()

    # Step 4 first check: the model read this symbol as two classes and the tag
    # could not tell which is right (remove_duplicates.py), so a person decides.
    if item.other_class:
        return Decision(REVIEW, ("S26",), f"symbol read both as {item.item_class} and as {item.other_class}")

    # Step 1: drawing information (S01). Off-page connectors are not equipment.
    if item.item_class == "inlet/outlet":
        return Decision(EXCLUDE, ("S01",), "off-page connector (drawing information)")

    # Step 4: identify the type (Section 3). The class comes from the symbol
    # shape, the kind from the tag prefix. If the prefix belongs to another
    # class, one of the two readings is wrong, so a person decides (S26).
    prefix = tag_prefix(tag, prefixes)
    kind = ""
    if prefix:
        prefix_class, kind = prefixes[prefix]
        if prefix_class != item.item_class:
            return Decision(REVIEW, ("S26",),
                            f"symbol read as {item.item_class}, but tag prefix {prefix} belongs to {prefix_class}",
                            kind)

    # Step 5: valves.
    if item.item_class == "valve":
        if not tag:
            # Without a tag the valve kind is unknown, so a check valve cannot be ruled out.
            return Decision(REVIEW, ("S25",), "valve with no readable tag: kind unknown")
        if not prefix:
            return Decision(REVIEW, ("S27",), f"valve tag '{tag}' has no known prefix: kind unknown")
        status, rule, reason = VALVE_RULES.get(kind, OTHER_VALVE)
        return Decision(status, (rule,), reason, kind)

    # Step 6: instruments, by bubble type.
    if item.item_class == "instrumentation":
        if not tag:
            return Decision(REVIEW, ("S25",), "instrument with no readable tag: bubble type unknown")
        if not prefix:
            return Decision(REVIEW, ("S27",), f"instrument tag '{tag}' has no known prefix: bubble type unknown")
        status, rule, reason = INSTRUMENT_RULES[kind]
        return Decision(status, (rule,), reason, kind)

    # Step 8: major equipment (S04), then step 10: an Include item needs a tag (S25).
    if item.item_class in MAJOR_EQUIPMENT:
        if not tag:
            return Decision(REVIEW, ("S04", "S25"), f"{item.item_class} with no readable tag")
        return Decision(INCLUDE, ("S04",), f"major equipment ({item.item_class})")

    # Step 9: small items. A general item with a known tag prefix may be
    # equipment, so a person decides; an untagged one is a pipe fitting.
    if item.item_class == "general":
        if prefix:
            status, rule, reason = GENERAL_TAGGED[kind]
            return Decision(status, (rule,), reason, kind)
        return Decision(EXCLUDE, ("S23",), "pipe fitting (flange, cap, reducer, connection or insulation)")

    # Step 11: nothing applied.
    return Decision(REVIEW, ("S27",), f"unknown class '{item.item_class}'")


def decide_all(items: list[Item], prefixes: dict[str, tuple[str, str]]) -> dict[int, Decision]:
    return {item.id: decide(item, prefixes) for item in items}
