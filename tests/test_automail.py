import qbank as qb
from tabs.automail import points_each, section_item_points
from tests.olat import ALL_RIGHT, HALF, export


def test_points_each_only_when_all_questions_are_worth_the_same():
    assert points_each([2, 2, 2], 6) == 2
    assert points_each([4, 4, 4, 6], 18) is None   # average 4.5 used to give "je 4.5 Punkte"
    assert points_each([1, 2], 3) is None           # average 1.5, same problem
    assert points_each([2, 2], 5) is None           # max overridden in the sidebar: give the total
    assert points_each([], 0) is None


def test_section_item_points_leaves_out_excluded_questions():
    xlsx = export([("Anna", "Muster", "20-111-111", ALL_RIGHT), ("Cleo", "Halb", "20-333-333", HALF)])
    items, data = qb.students_data(xlsx)
    matches = qb.match_items(qb.empty_bank(), items)
    exam = {"KPrim": ["Frage A", "Frage B"]}
    assert section_item_points(exam, items, data, matches) == {"KPrim": [2.0, 2.0]}
    assert section_item_points(exam, items, data, matches, excluded={2}) == {"KPrim": [2.0]}
    assert section_item_points({"KPrim": ["Frage A"]}, items, data, matches) == {}  # does not line up
