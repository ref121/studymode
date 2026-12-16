#!/usr/bin/env python3
"""Build content/grade8-python.json: the hand-written sample questions + the question families.

    python3 tools/authoring/grade8.py && python3 tools/verify.py --only grade8-python
"""
import json
from pathlib import Path

from common import Bank
from g8_sp01_sp02 import sp01, sp02
from g8_sp03_sp05 import sp03, sp04, sp05
from g8_extra import extra
from g8_review import UNIT as REVIEW_UNIT, review

PATH = Path(__file__).resolve().parents[2] / "content" / "grade8-python.json"

UNITS = [
    {"id": "SP01", "title": "SP01 · פלט ופונקציה", "topics": [
        {"id": "SP01.print", "title": "print ומרכאות"}, {"id": "SP01.order", "title": "סדר שורות בפלט"},
        {"id": "SP01.comments", "title": "הערות"}, {"id": "SP01.func", "title": "פונקציות"},
        {"id": "SP01.errors", "title": "תיקון שגיאות"}]},
    {"id": "SP02", "title": "SP02 · מציירים עם Turtle", "topics": [
        {"id": "SP02.state", "title": "מיקום וכיוון"}, {"id": "SP02.geometry", "title": "צורות וזוויות"},
        {"id": "SP02.pen", "title": "עט מורם ועט מורד"}, {"id": "SP02.object", "title": "אובייקט, פעולה ופרמטר"},
        {"id": "SP02.pseudo", "title": "מפסאודו־קוד לקוד"}]},
    {"id": "SP03", "title": "SP03 · משתנים, קלט וחישובים", "topics": [
        {"id": "SP03.vars", "title": "משתנים והשמה"}, {"id": "SP03.types", "title": "טיפוסים והמרות"},
        {"id": "SP03.input", "title": "קלט"}, {"id": "SP03.trace", "title": "מעקב אחרי משתנים"},
        {"id": "SP03.divmod", "title": "מנה ושארית"}, {"id": "SP03.math", "title": "הספרייה math"}]},
    {"id": "SP04", "title": "SP04 · תנאים", "topics": [
        {"id": "SP04.compare", "title": "השוואות, True ו־False"}, {"id": "SP04.if", "title": "if, elif, else"},
        {"id": "SP04.logic", "title": "and, or, not"}, {"id": "SP04.nested", "title": "תנאים מקוננים ומקרי גבול"}]},
    {"id": "SP05", "title": "SP05 · לולאות", "topics": [
        {"id": "SP05.for", "title": "for ו־range"}, {"id": "SP05.count", "title": "מונה וצובר"},
        {"id": "SP05.loopif", "title": "if בתוך לולאה"}, {"id": "SP05.turtle", "title": "לולאות עם Turtle"},
        {"id": "SP05.while", "title": "while (העשרה)"}, {"id": "SP05.nested", "title": "לולאות מקוננות (העשרה)"}]},
]

data = json.loads(PATH.read_text(encoding="utf-8"))
samples = [q for q in data["questions"] if q["id"] in {
    "SP02-001", "SP02-002", "SP02-003", "SP02-004", "SP02-005", "SP03-001", "SP03-002", "SP03-003", "SP03-004", "SP03-005"}]
for q in samples:
    if q["topic"] == "SP03.input" and q["type"] == "output":
        pass
bank = Bank()
for build in (sp01, sp02, sp03, sp04, sp05, extra, review):
    build(bank)
for q in bank.questions:
    if q["unit"] == REVIEW_UNIT["id"]:
        q["lint_unit"] = "SP04"  # the review covers SP01-SP04 only
data["units"] = UNITS + [REVIEW_UNIT]  # the review unit stays last: the app hides it from the course list
data["questions"] = samples + bank.questions
PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(data['questions'])} questions written")
