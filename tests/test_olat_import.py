import qbank as qb
from core import parse_olat
from tests.olat import ALL_RIGHT, HALF, export

STUDENTS = [("Anna", "Muster", "20-111-111", ALL_RIGHT),
            ("Ben", "Leer", "20-222-222", None),          # registered, never started
            ("Cleo", "Halb", "20-333-333", HALF)]


def test_students_without_points_are_left_out_of_grading():
    df, exam = parse_olat(export(STUDENTS))
    assert exam == {"KPrim": ["Frage A", "Frage B"]}
    assert df["Vorname"].tolist() == ["Anna", "Cleo"]
    assert df.attrs["absent"] == ["Ben Leer"]


def test_students_without_points_are_left_out_of_item_analysis():
    items, data = qb.students_data(export(STUDENTS))
    assert len(items) == 2 and len(data) == 2


def test_zero_points_still_counts():
    wrong = [["-", "-", "+", "+"], ["-", "+", "-", "+"]]
    df, _ = parse_olat(export([("Dora", "Null", "20-444-444", wrong)]))
    assert df["Vorname"].tolist() == ["Dora"] and df["KPrim"].iloc[0] == 0
