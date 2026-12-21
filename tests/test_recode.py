"""Recoding a wrongly keyed answer after the exam: points are recalculated from the students' answers."""
import io
import itertools

import pandas as pd

import qbank as qb
from core import parse_olat, sum_sections
from tests.olat import KEYS, export

# every way to answer "Frage A", "Frage B" always right: the scoring of A is fully visible in the data
STUDENTS = [(f"S{i}", "Test", f"20-000-{i:03d}", [list(a), KEYS[1]])
            for i, a in enumerate(itertools.product("+-", repeat=4))]


def _points(frame, it):
    return pd.to_numeric(frame.iloc[:, it["cols"]["points"]], errors="coerce").tolist()


def test_kprim_scoring_is_learned_from_the_export():
    items, data = qb.students_data(export(STUDENTS))
    keys, f, fit = qb.kprim_scoring(items[0], data)
    assert keys == KEYS[0] and fit == 1.0
    assert f == {0: 0.0, 1: 0.0, 2: 0.0, 3: 1.0, 4: 2.0}


def test_recoding_a_kprim_statement_changes_points_and_section_total():
    xlsx = export(STUDENTS)
    items, data = qb.students_data(xlsx)
    rec = {"1": {"keys": {"4": "+"}}}  # statement 4 of Frage A was keyed "-", should have been "+"
    new, notes = qb.recode_frame(items, data, rec, data)
    assert notes == []
    new_key = KEYS[0][:3] + ["+"]
    for row, (_, _, _, (a, _b)) in zip(_points(new, items[0]), STUDENTS):
        right = sum(x == y for x, y in zip(a, new_key))
        assert row == (2.0 if right == 4 else 1.0 if right == 3 else 0.0)
    # grading path: question column and section sum follow
    df, exam = parse_olat(xlsx)
    df, _ = qb.recode_frame(items, df, rec, data)
    df, changed = sum_sections(df, exam)
    assert changed == {"KPrim": sum(1 for o, n in zip(_points(data, items[0]), _points(new, items[0])) if o != n)}
    assert (df["KPrim"] == df["Frage A"].astype(float) + 2.0).all()


def test_manual_point_corrections_are_kept():
    items, data = qb.students_data(export(STUDENTS * 2))  # (one hand correction in 32 keeps the 95 % fit)
    data = data.copy()
    pc = items[0]["cols"]["points"]
    all_right = next(i for i, s in enumerate(STUDENTS) if s[3][0] == KEYS[0])
    data.iat[0, pc] = 0.5  # someone (all "+": 2 right → 0 points) was given 0.5 by hand
    new, notes = qb.recode_frame(items, data, {"1": {"keys": {"3": "+", "4": "+"}}}, data)
    assert notes == []
    assert new.iat[0, pc] == 0.5 + 2.0  # now all four right: +2
    assert new.iat[all_right, pc] == 0.0  # was all right, now two wrong


def test_unchanged_without_recoding_and_item_analysis_uses_the_new_key():
    items, data = qb.students_data(export(STUDENTS))
    assert qb.recode_frame(items, data, {}, data)[0] is data
    ia = qb.item_analysis(items, data, [{"q": None, "via": ""}] * 2, qb.recode_keys(items, {"1": {"keys": {"4": "+"}}}))
    row = ia[(ia["no"] == 1) & (ia["level"] == "statement")].iloc[3]
    assert row["key"] == "+ (recoded)" and row["p"] == 0.5


def _fib_export(answers):
    """One section with one gap question; answers: list of (answer, points)."""
    r0 = [None] * 4 + ['Sektion "Lückentext"', "Lücke", None, None]
    r1 = ["Vorname", "Nachname", "Matrikelnummer", "Anmeldename", "Punkte", "1_FIB1", "Pkt", "Kommentar"]
    rows = [[f"S{i}", "T", f"20-111-{i:03d}", f"s{i}", p, a, p, None] for i, (a, p) in enumerate(answers)]
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        pd.DataFrame([r0, r1] + rows).to_excel(w, sheet_name="Resultate", header=False, index=False)
    return buf.getvalue()


def test_gap_answer_accepted_or_rejected():
    xlsx = _fib_export([("Steigung", 1), ("Steigung", 1), ("Effektstärke", 0), ("Effekt", 0)])
    items, data = qb.students_data(xlsx)
    items[0]["type"] = "FIB"  # (no "Zusaetzliche Informationen" sheet in this small file)
    assert qb.recodable(items[0]) == "FIB"
    vals, full, fit = qb.fib_scoring(items[0], data)
    assert vals == {"Steigung": 1.0, "Effektstärke": 0.0, "Effekt": 0.0} and full == 1.0 and fit == 1.0
    new, _ = qb.recode_frame(items, data, {"1": {"answers": {"Effektstärke": 1, "Steigung": 0}}}, data)
    assert _points(new, items[0]) == [0.0, 0.0, 1.0, 0.0]


def test_recoding_is_stored_with_the_exam():
    import json
    bank = {}
    res = pd.DataFrame({"grade": [4.0, 5.0]})
    rec = {"1": {"keys": {"4": "+"}}, "21": {"answers": {"Effektstärke": 1}}}
    assert qb.save_exam(bank, "X", "2026-01-01", {"results": res, "recoded": rec}, "me")
    assert json.loads(bank["Exams"]["recoded"].iloc[0]) == rec
    assert qb.load_exam(bank, "X")["recoded"] == rec


def test_question_left_alone_when_olat_scoring_cannot_be_reproduced():
    items, data = qb.students_data(export(STUDENTS))
    data = data.copy()
    data.iat[0, items[0]["cols"]["points"]] = 0.5  # 1 of 16 students off: below 95 %
    new, notes = qb.recode_frame(items, data, {"1": {"keys": {"4": "+"}}}, data)
    assert len(notes) == 1 and _points(new, items[0]) == _points(data, items[0])


def test_gap_left_alone_when_the_same_answer_got_different_points():
    xlsx = _fib_export([("Steigung", 1), ("Steigung", 0.5), ("Effekt", 0)])  # partial credit by hand
    items, data = qb.students_data(xlsx)
    items[0]["type"] = "FIB"
    new, notes = qb.recode_frame(items, data, {"1": {"answers": {"Effekt": 1}}}, data)
    assert len(notes) == 1 and _points(new, items[0]) == _points(data, items[0])
