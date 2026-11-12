"""Removing copies of the same symbol before the criteria are applied."""

from pid_scope.config import load_tag_prefixes
from pid_scope.core.models import Box, Item
from pid_scope.core.remove_duplicates import remove_duplicates

PREFIXES = load_tag_prefixes()



def make(item_id, item_class, box, tag=""):
    return Item(id=item_id, item_class=item_class, box=Box(*box), tag=tag)


def test_same_symbol_read_as_two_classes_keeps_the_one_matching_its_tag():
    # Drawing 412: relief valve RV-77901 was also read as a fitting with tag "KV-77901".
    items = [make(1, "general", (2327, 946, 2385, 1004), "KV-77901"),
             make(2, "valve", (2326, 946, 2384, 1004), "RV-77901")]
    kept = remove_duplicates(items, PREFIXES, merge_iou=0.5)
    assert [(i.id, i.item_class) for i in kept] == [(2, "valve")]


def test_cut_off_copy_of_the_same_class_is_removed():
    items = [make(1, "valve", (4780, 1340, 4869, 1410), "MN-190"),
             make(2, "valve", (4775, 1343, 4820, 1410), "MN-190")]
    assert [i.id for i in remove_duplicates(items, PREFIXES, merge_iou=0.5)] == [1]


def test_two_classes_that_the_tag_cannot_settle_go_to_review():
    # Drawing 91: an LG box read both as an off-page connector and as a fitting;
    # its prefix LG belongs to neither class.
    from pid_scope.core.criteria_rules import decide
    items = [make(1, "inlet/outlet", (3863, 3304, 3990, 3430), "175 LG-10 917"),
             make(2, "general", (3863, 3304, 3986, 3427), "175 LG-10 917")]
    kept = remove_duplicates(items, PREFIXES, merge_iou=0.5)
    assert len(kept) == 1 and kept[0].other_class
    assert decide(kept[0], PREFIXES).rule_ids == ("S26",)


def test_neighbours_of_different_classes_are_kept():
    # A flange touching a valve is a separate symbol, not a copy.
    items = [make(1, "valve", (100, 100, 160, 140), "GH-1"),
             make(2, "general", (150, 100, 175, 140))]
    assert len(remove_duplicates(items, PREFIXES, merge_iou=0.5)) == 2


def test_tag_is_kept_when_the_winner_has_none():
    items = [make(1, "valve", (0, 0, 100, 100), ""),
             make(2, "valve", (0, 0, 60, 100), "KL-1")]
    kept = remove_duplicates(items, PREFIXES, merge_iou=0.5)
    assert len(kept) == 1 and kept[0].tag == "KL-1"
