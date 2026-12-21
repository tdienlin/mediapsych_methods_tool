import io

import openpyxl
import pandas as pd

import qbank as qb


def bank_with(stem, statement):
    bank = qb.empty_bank()
    qb.add_question(bank, {"type": "KPRIM", "title": "Signifikanz", "stem": stem, "points": "2",
                           "parts": [{"text": statement, "key": "+"}, {"text": "Zwei", "key": "-"},
                                     {"text": "Drei", "key": "+"}, {"text": "Vier", "key": "-"}]}, "t", "test")
    return bank


def roundtrip(bank):
    return qb.bank_from_xlsx(qb.bank_to_xlsx(bank))[0]


def test_empty_archive_saves():
    b = roundtrip(qb.empty_bank())
    assert b["Questions"].empty


def test_text_starting_with_equals_sign_survives_save_and_reload():
    b = roundtrip(bank_with("= 0.05 ist das übliche Signifikanzniveau.", "=Mittelwert"))
    assert b["Questions"]["stem"].iloc[0] == "= 0.05 ist das übliche Signifikanzniveau."
    assert "=Mittelwert" in b["Parts"]["text"].tolist()


def test_word_line_break_and_control_characters_do_not_break_the_save():
    b = roundtrip(bank_with("Zeile 1\x0bZeile 2\x07", "Aus\x01sage"))
    assert b["Questions"]["stem"].iloc[0] == "Zeile 1\nZeile 2"
    assert "Aussage" in b["Parts"]["text"].tolist()


def test_stored_exam_whose_data_starts_with_equals_sign_reopens():
    bank = qb.empty_bank()
    payload = {"results": pd.DataFrame({"Vorname": ["=Anna"], "grade": [4.0]}), "note": "=" * 40000}
    assert qb.save_exam(bank, "Test hs26", "2026-12-18", payload, "t")
    loaded = qb.load_exam(roundtrip(bank), "Test hs26")
    assert loaded["note"] == "=" * 40000 and loaded["results"]["Vorname"].iloc[0] == "=Anna"


def test_olat_export_keeps_equals_sign_as_text():
    q = {"type": "KPRIM", "title": "T", "stem": "=Frage", "points": "2",
         "parts": [{"text": "=a", "key": "+"}, {"text": "b", "key": "-"}, {"text": "c", "key": "+"},
                   {"text": "d", "key": "-"}]}
    ws = openpyxl.load_workbook(io.BytesIO(qb.export_olat_xlsx([q]))).active
    cells = [c for row in ws.iter_rows() for c in row if c.value in ("=Frage", "=a")]
    assert len(cells) == 2 and all(c.data_type == "s" for c in cells)
