"""The label definition must match INEI's ENDES variables (checked against HC56A/HC57A in the pipeline)."""
from pipeline.anaemia import altitude_adjustment, is_anaemic, threshold


def test_no_adjustment_below_500_m():
    assert altitude_adjustment(None) == 0
    assert altitude_adjustment(0) == 0
    assert altitude_adjustment(499) == 0


def test_adjustment_is_rounded_up_like_inei():
    # Values observed in ENDES 2024-2025 (HC53 - HC56A) at these cluster altitudes.
    assert altitude_adjustment(500) == 3
    assert altitude_adjustment(2383) == 16
    assert altitude_adjustment(3800) == 26
    assert altitude_adjustment(4000) == 28


def test_cut_offs_by_age():
    assert threshold(6) == 105 and threshold(23) == 105
    assert threshold(24) == 110 and threshold(59) == 110


def test_label():
    assert is_anaemic(120, 3800, 12)          # 120 - 26 = 94 < 105
    assert not is_anaemic(110, 100, 30)       # exactly the cut-off is not anaemia
    assert is_anaemic(109, 100, 30)
