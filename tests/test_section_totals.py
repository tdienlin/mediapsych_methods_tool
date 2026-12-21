import io

import pandas as pd

from core import parse_olat
from sidebar import DEFAULT_CUTS, _grade
from tests.olat import ALL_RIGHT, HALF, export

STUDENTS = [("Anna", "Muster", "20-111-111", ALL_RIGHT),
            ("Ben", "Leer", "20-222-222", None),
            ("Cleo", "Halb", "20-333-333", HALF)]


def _edit_points(xlsx, row, col, value):
    """Change one cell of the export, as someone correcting points in Excel would (section sum left as is)."""
    raw = pd.read_excel(io.BytesIO(xlsx), header=None)
    raw.iat[row, col] = value
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        raw.to_excel(w, sheet_name="Resultate", header=False, index=False)
    return buf.getvalue()


def test_untouched_export_has_no_mismatch():
    df, _ = parse_olat(export(STUDENTS))
    assert df["KPrim"].tolist()[0] == 4.0 and pd.isna(df["KPrim"].iloc[1])
    assert df.attrs["sum_mismatch"] == {}


def test_points_corrected_in_excel_change_the_total_and_grade():
    # Anna (row 2): "Frage A" points (column 9) corrected from 2 to 0, section sum still says 4
    df, exam = parse_olat(_edit_points(export(STUDENTS), 2, 9, 0.0))
    assert df.loc[df["Vorname"] == "Anna", "KPrim"].iloc[0] == 2.0
    assert df.attrs["sum_mismatch"] == {"KPrim": 1}
    graded, _ = _grade(df[["Vorname", "Nachname", "Matrikelnummer", "KPrim"]], ["KPrim"], 4.0, DEFAULT_CUTS, False)
    assert graded.loc[graded["Vorname"] == "Anna", "student_total"].iloc[0] == 2.0
