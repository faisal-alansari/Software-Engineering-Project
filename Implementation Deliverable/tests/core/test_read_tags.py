"""Turning the OCR lines of one tag into its KKS code (step 3)."""

import pytest

from pid_scope.core.read_tags import kks_from_lines


@pytest.mark.parametrize("lines, expected", [
    (["MBV21", "AA301"], "MBV21 AA301"),                      # valve tag: system + equipment
    (["PI", "MBV21", "CP503"], "MBV21 CP503"),                # instrument tag with a function row
    (["TICS+", "11MBL10", "CT101"], "11MBL10 CT101"),         # plant digits in the system code
    (["MBQ13", "AA001"], "MBQ13 AA001"),                      # MBQ13 is the system, not an equipment code
    (["MBA51", "AP0O2"], "MBA51 AP002"),                      # O read for 0 in a digit place
    (["M8V3O", "AA3O5"], "MBV30 AA305"),                      # 8 for B and O for 0, fixed by position
    (["MBA53", "AA152B"], "MBA53 AA152b"),                    # side letter cell
    (["TDA+S+-", "MBM12", "CT1"], ""),                        # incomplete code on the drawing
    ([], ""),                                                 # nothing readable (e.g. a false box)
    (["AA301"], ""),                                          # equipment without system
])
def test_kks_from_lines(lines, expected):
    assert kks_from_lines(lines) == expected
