import numpy as np
import pandas as pd
import pytest

from core import round_half_up
from sidebar import DEFAULT_CUTS, _grade


def grade_of(points, grading_max=100, cuts=DEFAULT_CUTS, award_kp=False):
    res = pd.DataFrame({"Vorname": ["A"] * len(points), "Nachname": ["B"] * len(points),
                        "Matrikelnummer": [f"20-000-{i:03d}" for i in range(len(points))], "S": points})
    graded, _ = _grade(res, ["S"], grading_max, cuts, award_kp)
    return graded


@pytest.mark.parametrize("value, expected", [(54.5, 55), (44.5, 45), (0.5, 1), (54.4, 54), (54.6, 55),
                                             (55.0, 55), (100 / 48 * 26, 54), (54.49999999999, 55)])
def test_round_half_up(value, expected):
    assert round_half_up(pd.Series([value])).iloc[0] == expected


def test_half_percent_rounds_up_to_the_next_grade():
    g = grade_of([54.5, 44.5, 54.4])
    assert g["percent_round"].tolist() == [55, 45, 54]
    assert g["grade"].tolist() == [4.0, 3.5, 3.5]


def test_kulanzpunkt_uses_the_same_rounding():
    g = grade_of([53.5], award_kp=True)  # +1 point = 54.5 % = 55 % = pass
    assert g["disc_pt"].iloc[0] == 1 and g["grade"].iloc[0] == 4.0 and g["percent_kp"].iloc[0] == 55


def test_48_point_exam_unchanged():
    g = grade_of([26, 27, 24], grading_max=48)
    assert g["grade"].tolist() == [3.5, 4.0, 3.5]
    assert g["disc_pt"].tolist() == [1, 0, 0]


def test_cutoffs_must_rise_strictly():
    from sidebar import cuts_ok
    assert cuts_ok(DEFAULT_CUTS)
    assert not cuts_ok([5, 15, 25, 35, 45, 55, 55, 75, 85, 95])  # two equal: pd.cut would crash
    assert not cuts_ok([5, 15, 25, 35, 45, 65, 55, 75, 85, 95])
