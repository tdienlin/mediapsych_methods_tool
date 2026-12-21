import pandas as pd

import qbank as qb
from core import parse_olat
from tests.olat import ALL_RIGHT, HALF, export

LABEL = "Statistik hs26 (Main)"
FIRST = export([("Anna", "Muster", "20-111-111", ALL_RIGHT), ("Cleo", "Halb", "20-333-333", HALF)])
OTHER = export([("Dora", "Neu", "21-444-444", HALF), ("Emil", "Neu", "21-555-555", ALL_RIGHT),
                ("Fritz", "Neu", "21-666-666", HALF)])


def archive_with_first_exam():
    bank = qb.empty_bank()
    qb.record_results(bank, FIRST, LABEL, "t", dirty=False)
    return bank


def test_new_label_is_no_conflict():
    assert qb.exam_conflict(qb.empty_bank(), LABEL, FIRST) is None


def test_same_exam_uploaded_again_is_no_conflict():
    assert qb.exam_conflict(archive_with_first_exam(), LABEL, FIRST) is None


def test_other_results_under_the_same_label_are_a_conflict():
    assert qb.exam_conflict(archive_with_first_exam(), LABEL, OTHER) == (2, 3)


def test_conflict_uses_the_stored_grading_when_there_is_one():
    bank = archive_with_first_exam()
    res, _ = parse_olat(FIRST)
    qb.save_exam(bank, LABEL, "2026-12-18", {"results": res.assign(grade=4.0)}, "t")
    assert qb.exam_conflict(bank, LABEL, FIRST) is None
    assert qb.exam_conflict(bank, LABEL, OTHER) == (2, 3)
