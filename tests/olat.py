"""Build tiny fake OLAT results exports for tests (same layout as a real export: row 1 = blocks,
row 2 = column headers, then one row per student)."""
import io

import pandas as pd

KEYS = [["+", "+", "-", "-"], ["+", "-", "+", "-"]]  # two KPrim questions, 2 points each, one section


def export(students):
    """students: list of (Vorname, Nachname, Matrikelnummer, answers) with answers = [[4 x '+'/'-'], [..]] or
    None for someone registered who never started (all cells empty). Returns xlsx bytes."""
    r0 = [None] * 4 + ['Sektion "KPrim"']
    r1 = ["Vorname", "Nachname", "Matrikelnummer", "Anmeldename", "Punkte"]
    for n, title in enumerate(["Frage A", "Frage B"], start=1):
        r0 += [title, None, None, None, None, None]
        r1 += [f"{n}_KP{j}" for j in range(1, 5)] + ["Pkt", "Kommentar"]
    rows = []
    for vn, nn, mk, answers in students:
        row = [vn, nn, mk, vn.lower()]
        if answers is None:
            rows.append(row + [None] * (len(r1) - 4))
            continue
        pts = []
        for a, k in zip(answers, KEYS):
            right = sum(x == y for x, y in zip(a, k))
            pts.append(2.0 if right == 4 else 1.0 if right == 3 else 0.0)
        row.append(sum(pts))
        for a, p in zip(answers, pts):
            row += a + [p, None]
        rows.append(row)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        pd.DataFrame([r0, r1] + rows).to_excel(w, sheet_name="Resultate", header=False, index=False)
    return buf.getvalue()


ALL_RIGHT = [KEYS[0], KEYS[1]]
HALF = [["+", "+", "-", "+"], ["-", "+", "-", "+"]]  # 1 + 0 points
