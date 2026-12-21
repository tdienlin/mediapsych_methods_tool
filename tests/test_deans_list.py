import io

import openpyxl
import pandas as pd
import pytest

from core import fill_deans_list, matnr_key


@pytest.mark.parametrize("v, key", [("24-742-959", "24742959"), (24742959, "24742959"), (24742959.0, "24742959"),
                                    (" 24.742.959 ", "24742959"), ("09-123-456", "9123456"), (9123456, "9123456"),
                                    (None, ""), (float("nan"), "")])
def test_matnr_key(v, key):
    assert matnr_key(v) == key


def deans_list(rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Bewertungsliste"])
    ws.append([])
    ws.append(["Nachname", "Vorname", "Matrikelnummer", "Modulbewertung"])
    for r in rows:
        ws.append(list(r) + [None])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def grades_on(xlsx):
    ws = openpyxl.load_workbook(io.BytesIO(xlsx)).active
    return {ws.cell(r, 1).value: ws.cell(r, 4).value for r in range(4, ws.max_row + 1)}


def test_number_column_with_an_empty_cell_still_matches():
    # results Matrikelnummer read as float because one row is empty: 24742959.0
    results = pd.DataFrame({"Vorname": ["Anna", "Ben", "X"], "Nachname": ["Muster", "Beispiel", "Y"],
                            "Matrikelnummer": [24742959.0, 9123456.0, None], "grade": [4.5, 5.0, 1.0]})
    out, rep = fill_deans_list(deans_list([("Muster", "Anna", "24-742-959"), ("Beispiel", "Ben", "09-123-456")]),
                               results)
    assert rep["filled"] == 2 and rep["no_result"] == [] and rep["not_on_list"] == []
    assert grades_on(out) == {"Muster": "4.50", "Beispiel": "5.00"}
