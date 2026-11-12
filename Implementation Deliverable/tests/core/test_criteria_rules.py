"""The criteria rules: one test per rule path, with made-up items.

Rules that cannot be met on the synthetic drawings (e.g. S04 major
equipment) are still checked here, as the criteria promise.
"""

import pytest

from pid_scope.config import load_tag_prefixes
from pid_scope.core.criteria_rules import (GENERAL_TAGGED, INSTRUMENT_RULES, VALVE_RULES, decide,
                                           tag_prefix)
from pid_scope.core.models import Box, Item

PREFIXES = load_tag_prefixes()


def item(item_class: str, tag: str = "") -> Item:
    return Item(id=1, item_class=item_class, box=Box(0, 0, 10, 10), tag=tag)


def result(item_class: str, tag: str = "") -> tuple[str, tuple[str, ...]]:
    decision = decide(item(item_class, tag), PREFIXES)
    return decision.status, decision.rule_ids


@pytest.mark.parametrize("tag, expected", [
    ("ERV-2-79", ("Include", ("S19",))),     # relief valve
    ("RV-82898", ("Include", ("S19",))),     # relief valve, other shape
    ("KL-79352", ("Exclude", ("S18",))),     # check valve
    ("CV-29218", ("Include", ("S20",))),     # valve with an actuator
    ("GH-47776", ("Include", ("S21",))),     # manual valve
    ("WX-38569", ("Include", ("S21",))),     # manual valve, filled bowtie
    ("", ("Review", ("S25",))),              # no tag: kind unknown
    ("ZZ-123", ("Review", ("S27",))),        # unknown prefix
])
def test_valves(tag, expected):
    assert result("valve", tag) == expected


@pytest.mark.parametrize("tag, expected", [
    ("GI 285", ("Include", ("S06",))),           # field-mounted plain circle
    ("GRI 781", ("Include", ("S06",))),
    ("RO-10922", ("Exclude", ("S23",))),         # restriction orifice
    ("SDL 721", ("Exclude", ("S09",))),          # control room
    ("DDL 807", ("Exclude", ("S09",))),          # auxiliary panel
    ("ZLC 601", ("Exclude", ("S09",))),          # DCS shared display
    ("STA", ("Review", ("S27",))),               # plain square
    ("175 LG-10 917", ("Review", ("S27",))),     # LG box, prefix not at the start
    ("", ("Review", ("S25",))),
])
def test_instruments(tag, expected):
    assert result("instrumentation", tag) == expected


@pytest.mark.parametrize("tag, expected", [
    ("", ("Exclude", ("S23",))),             # untagged fitting
    ('6"x4"', ("Exclude", ("S23",))),        # pipe size is not a tag
    ("INS (-20°C)", ("Exclude", ("S23",))),  # insulation note is not a tag
    ("OP-54069", ("Review", ("S27",))),
    ("CS-40", ("Review", ("S27",))),
])
def test_general_items(tag, expected):
    assert result("general", tag) == expected


def test_class_and_prefix_disagree_goes_to_review():
    # A valve symbol with the fitting prefix OP-, and a general item with a check-valve tag.
    assert result("valve", "OP-70433") == ("Review", ("S26",))
    assert result("general", "KL-81413") == ("Review", ("S26",))
    assert result("general", "STA") == ("Review", ("S26",))


def test_major_equipment_and_drawing_information():
    assert result("pump", "P-101") == ("Include", ("S04",))
    assert result("tank", "") == ("Review", ("S04", "S25"))
    assert result("inlet/outlet", "AV-1") == ("Exclude", ("S01",))
    assert result("something_else", "") == ("Review", ("S27",))


def test_decision_carries_kind_and_reason():
    decision = decide(item("valve", "KL-79352"), PREFIXES)
    assert decision.kind == "check_z"
    assert "check valve" in decision.reason


def test_every_kind_in_the_prefix_table_has_a_rule():
    # A new prefix row with a kind the rules do not know would otherwise crash.
    for item_class, kind in PREFIXES.values():
        if item_class == "instrumentation":
            assert kind in INSTRUMENT_RULES
        elif item_class == "general":
            assert kind in GENERAL_TAGGED
        else:
            assert item_class == "valve"  # unknown valve kinds fall back to S21 by design


def test_tag_prefix_search():
    assert tag_prefix("175 LG-10 917", PREFIXES) == "LG"
    assert tag_prefix('13"', PREFIXES) == ""
    assert tag_prefix("erv-1-31", PREFIXES) == "ERV"
    assert set(VALVE_RULES) <= {kind for _, kind in PREFIXES.values()}
