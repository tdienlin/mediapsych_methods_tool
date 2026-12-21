import qbank as qb
from core import parse_olat
from sidebar import DEFAULT_CUTS, _grade
from tests.olat import ALL_RIGHT, HALF, export

# Wanted behaviour: someone in the export without any points (registered, never started) counts as
# 0 points / grade 1, in the grades and in the statistics.
STUDENTS = [("Anna", "Muster", "20-111-111", ALL_RIGHT),
            ("Ben", "Leer", "20-222-222", None),
            ("Cleo", "Halb", "20-333-333", HALF)]


def test_students_without_points_get_grade_1():
    df, exam = parse_olat(export(STUDENTS))
    assert df["Vorname"].tolist() == ["Anna", "Ben", "Cleo"]
    graded, _ = _grade(df[["Vorname", "Nachname", "Matrikelnummer", "KPrim"]], ["KPrim"], 4.0, DEFAULT_CUTS, False)
    assert graded.loc[graded["Vorname"] == "Ben", "grade"].iloc[0] == 1.0


def test_students_without_points_count_in_item_analysis():
    items, data = qb.students_data(export(STUDENTS))
    assert len(items) == 2 and len(data) == 3
