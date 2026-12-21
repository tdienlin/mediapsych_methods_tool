import qbank as qb
from tests.olat import ALL_RIGHT, HALF, export

KP = lambda: [{"text": t, "key": k} for t, k in zip("abcd", "++--")]


def test_question_deleted_after_planning_does_not_break_linking():
    bank = qb.empty_bank()
    qa, _ = qb.add_question(bank, {"type": "KPRIM", "title": "Frage A", "stem": "A?", "points": "2", "parts": KP()},
                            "t", "test")
    qb_, _ = qb.add_question(bank, {"type": "KPRIM", "title": "Frage B", "stem": "B?", "points": "2", "parts": KP()},
                             "t", "test")
    exam = [dict(qb.question_dict(bank, q), src_qid=q) for q in (qa, qb_)]
    qb.commit_planned(bank, exam, "Test hs26 (Main)", "t")
    qb.delete_question(bank, qb_, "t")

    xlsx = export([("Anna", "Muster", "20-111-111", ALL_RIGHT), ("Cleo", "Halb", "20-333-333", HALF)])
    items, _ = qb.students_data(xlsx)
    m = qb.match_items(bank, items, planned="Test hs26 (Main)")
    assert m[0]["qid"] == qa and m[0]["via"] == "planned exam"
    assert m[1]["qid"] is None  # deleted: not linked, recorded as a title-only question instead
    rep = qb.record_results(bank, xlsx, "Test hs26 (Main)", "t", planned="Test hs26 (Main)", dirty=False)
    assert rep["matched_planned"] == 1 and rep["created"] == 1
