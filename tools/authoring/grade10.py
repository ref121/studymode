#!/usr/bin/env python3
"""Build content/grade10-csharp.json.

Sources (read only):
  1. the question banks of ref121/csharp-classroom-automation (P04-P13), each with C# checks,
  2. the previous studymode site (legacy/content.js, P07-P08 arrays and strings),
  3. new questions written here: condition fill, loop fill and memory tracing (g10_new.py).

    python3 tools/authoring/grade10.py [path/to/csharp-classroom-automation]
"""
from __future__ import annotations

import importlib
import json
import random
import re
import subprocess
import sys
from pathlib import Path

from g10_new import new_questions
from g10_p01_p03 import new_p01_p03

ROOT = Path(__file__).resolve().parents[2]
CS_REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "csharp-classroom-automation"
PATH = ROOT / "content" / "grade10-csharp.json"

UNITS = [
    ("P01", "P01 · טיפוסים, קלט וחלוקה"), ("P02", "P02 · if וביטויים בוליאניים"), ("P03", "P03 · בחירה בין מסלולים"),
    ("P04", "P04 · חילוק שלם, שארית ותנאים מקוננים"), ("P05", "P05 · לולאת while"), ("P06", "P06 · לולאת for"),
    ("P07", "P07 · מערכים"), ("P08", "P08 · מחרוזות ותווים"), ("P09", "P09 · פעולות"),
    ("P10", "P10 · אלגוריתמים על מערכים"), ("P11", "P11 · מערך דו־ממדי"), ("P12", "P12 · חיפוש בינארי ומיון"),
    ("P13", "P13 · מחלקות ועצמים"),
]
TOPIC_TITLES = {
    "basics": "יסודות", "loops": "לולאות", "think": "חשיבה ואתגר", "division": "חילוק ושארית", "nested": "תנאים מקוננים",
    "filter": "מסננת קלט", "accum": "מונה וצובר", "input": "קלט", "digits": "ספרות של מספר", "trace": "טבלת מעקב",
    "arrays": "מערכים", "strings": "מחרוזות", "fill": "השלמת קוד", "cond": "השלמת תנאי", "loopfill": "השלמת לולאה", "memory": "זיכרון והפניות",
    "types": "טיפוסים והמרות", "concat": "מחרוזת ועוד מספר", "bool": "ביטויים בוליאניים", "if": "משפט if", "elseif": "if מול else if",
}
TYPE_HINT = {
    "output": "הריצו את הקוד בראש, שורה אחרי שורה, ורשמו לעצמכם את ערכי המשתנים.",
    "mcq": "פסלו קודם את האפשרויות שבטוח לא נכונות.",
    "tf": "נסו למצוא דוגמה אחת שסותרת את הטענה.",
    "trace": "מלאו את הטבלה שורה אחרי שורה. כל שורה משתמשת בערכים שהיו לפניה.",
    "bug": "חפשו גבולות של לולאה, אתחול של משתנים, וסדר פעולות.",
    "parsons": "מה חייב להיות ראשון? הצהרות ואתחולים באים לפני הלולאה, והדפסת התוצאה אחריה.",
    "value": "חשבו בזהירות, ונסו כמה ערכים קטנים כדי לבדוק את עצמכם.",
}
TOPIC_TIP = {
    "division": "`/` בין שני int הוא חילוק שלם, ו־`%` נותן את השארית.",
    "digits": "`n % 10` נותן את ספרת האחדות, ו־`n / 10` מוחק אותה.",
    "loops": "בדקו את תנאי העצירה: כמה פעמים הלולאה באמת רצה?",
    "accum": "צובר מאותחל פעם אחת לפני הלולאה ומתעדכן בכל סיבוב.",
    "filter": "מסננת קלט חוזרת לבקש קלט כל עוד הוא לא תקין.",
    "nested": "בתנאי מקונן, התנאי הפנימי נבדק רק אם החיצוני התקיים.",
}


def load_banks() -> list[tuple[str, dict]]:
    sys.path.insert(0, str(CS_REPO))
    out = []
    for unit, mod in [("P04", "tools.p04")] + [(f"P{n:02d}", f"tools.p{n:02d}.bank") for n in range(5, 14)]:
        m = importlib.import_module(mod)
        out += [(unit, q) for q in m.QUESTIONS]
    return out


def strip_numbers(code: str) -> str:
    lines = code.split("\n")
    if all(re.match(r"^\d+ {2}", l) for l in lines if l.strip()):
        return "\n".join(re.sub(r"^\d+ {2}", "", l) for l in lines)
    return code


def from_bank(unit: str, q: dict) -> dict | None:
    if not q.get("verify"):
        return None
    t = q["type"]
    topic = f"{unit}.{q['topic']}"
    v = q["verify"][0]
    tip = TOPIC_TIP.get(q["topic"], "")
    base = {"id": f"{unit}-{q['id']}", "unit": unit, "topic": topic, "core": True, "prompt": q["prompt"],
            "source": f"csharp-classroom-automation/{unit.lower()}/{q['id']}", "feedback_auto": True}
    if t in ("output", "twotier"):
        out = dict(base, type="output", code=q["code"], answer=q["answer"], accepted=q.get("accepted", [q["answer"]]),
                   prompt="מה יודפס?" if t == "twotier" else q["prompt"],
                   hint=TYPE_HINT["output"] + (" " + tip if tip else ""),
                   explanation=(q.get("reason_answer", "") + " " if t == "twotier" else "") + f"הפלט הוא `{q['answer']}`." + (" " + tip if tip and t != "twotier" else ""),
                   verify=[{"kind": "stdout", "code": v["code"]}])
        return out
    if t == "edge":
        return dict(base, type="value", code=q.get("code"), answer=v["expect"], accepted=q.get("accepted", [v["expect"]]),
                    hint=TYPE_HINT["value"], explanation=f"התשובה היא `{v['expect']}`. נסו להריץ את המקרה בראש כדי לראות למה.",
                    verify=[{"kind": "stdout", "code": v["code"], "expect": v["expect"]}])
    if t in ("mcq", "tf", "bug"):
        return dict(base, type=t, code=q.get("code"), options=q["options"], answer=q["answer"],
                    hint=TYPE_HINT[t] + (" " + tip if tip else ""),
                    explanation=(f"התיקון: {q['answer']}." if t == "bug" else f"התשובה הנכונה: {q['answer']}."),
                    verify=[{"kind": "stdout", "code": x["code"], "expect": x["expect"]} for x in q["verify"]])
    if t == "trace":
        code = strip_numbers(q["code"])
        cells = q["cells"]
        names = list(dict.fromkeys(c["var"] for c in cells))
        expect = "\n".join(c["answer"] for c in cells)
        assert v["expect"].strip() == expect.strip(), q["id"]
        return dict(base, type="trace", code=code, vars=names, ask=[[c["line"], c["var"]] for c in cells],
                    answer={f"{c['line']}:{c['var']}": c["answer"] for c in cells},
                    hint=TYPE_HINT["trace"], explanation="הערכים לפי הסדר: " + ", ".join(f"`{c['var']} = {c['answer']}`" for c in cells) + ".",
                    verify=[{"kind": "stdout", "code": v["code"], "expect": expect}])
    if t == "parsons":
        if any("ReadLine" in l for l in q["answer"]):
            return None  # needs keyboard input that the bank does not give
        lines = q["options"]
        used, answer = set(), []
        for l in q["answer"]:
            i = next(i for i, x in enumerate(lines) if x == l and i not in used)
            used.add(i); answer.append(i)
        return dict(base, type="parsons", lines=lines, answer=answer, hint=TYPE_HINT["parsons"],
                    explanation="הסדר הנכון: הצהרות ואתחולים, אחר כך החישוב, ובסוף ההדפסה.",
                    verify=[{"kind": "parsons", "expect": v["expect"]}])
    return None


def legacy_questions() -> list[dict]:
    js = ROOT / "legacy" / "content.js"
    raw = subprocess.run(["node", "-e", f"""
const fs=require('fs'),vm=require('vm');const ctx={{window:{{}}}};vm.createContext(ctx);
vm.runInContext(fs.readFileSync({json.dumps(str(js))},'utf8'),ctx);
process.stdout.write(JSON.stringify(ctx.window.STUDY_CONTENT.questions));"""], capture_output=True, text=True, check=True).stdout
    out = []
    clean = lambda h: re.sub(r"</?b>", "", re.sub(r"<code>(.*?)</code>", r"`\1`", h or "")).replace("&lt;", "<").replace("&gt;", ">")
    for q in json.loads(raw):
        unit = "P07" if q["topic"] == "arrays" else "P08"
        base = {"id": f"L-{q['id']}", "unit": unit, "topic": f"{unit}.{q['topic']}", "core": True,
                "source": f"studymode legacy/{q['id']}", "explanation": clean(q.get("explain", ""))}
        if q["type"] == "output":
            out.append(dict(base, type="output", prompt=clean(q.get("prompt")) or "מה יודפס?", code=q["code"], answer=str(q["answer"]),
                            hint=TYPE_HINT["output"], verify=[{"kind": "stdout"}]))
        elif q["type"] == "order":
            lines = q["lines"]
            rnd = random.Random(q["id"])
            idx = list(range(len(lines)))
            while idx == sorted(idx):
                rnd.shuffle(idx)
            shown = [lines[i] for i in idx]
            used, answer = set(), []
            for l in lines:
                i = next(i for i, x in enumerate(shown) if x == l and i not in used)
                used.add(i); answer.append(i)
            out.append(dict(base, type="parsons", prompt=clean(q["prompt"]), lines=shown, answer=answer, hint=TYPE_HINT["parsons"],
                            verify=[{"kind": "parsons", "expect": "__RUN__"}]))
        elif q["type"] == "cell" and q.get("mode") == "value" and isinstance(q["final"][0], int):
            final = q["final"]
            out.append(dict(base, type="memory", prompt="מה יש במערך בסוף? מלאו את התאים החסרים.", code=q["code"],
                            memory={"vars": [{"name": q["name"], "ref": "A"}],
                                    "objects": [{"id": "A", "kind": "array", "type": "int[]", "cells": final, "expr": q["name"]}]},
                            ask=[f"A[{i}]" for i in range(len(final))],
                            hint="עקבו אחרי כל השמה לתא. תא שלא קיבל ערך נשאר 0.", verify=[{"kind": "memory"}]))
    return out


LEGACY_FIXES = {  # legacy bug questions: the fix of the marked line, and the expected output
    "A-b1": (2, "for (int i = 0; i < a.Length; i++)", "\nConsole.WriteLine(sum);", "13"),
    "A-b2": (1, "int max = t[0];", "", "-2"),
    "A-b3": (1, "for (int i = 0; i < a.Length; i++)", "", "7\n3\n5"),
    "A-b4": (6, "double avg = (double)sum / a.Length;", "\nConsole.WriteLine(avg);", "3.5"),
    "S-b1": (4, "    if (s[i] == 'l')", "\nConsole.WriteLine(count);", "2"),
}


def legacy_bugs() -> list[dict]:
    js = ROOT / "legacy" / "content.js"
    raw = subprocess.run(["node", "-e", f"""
const fs=require('fs'),vm=require('vm');const ctx={{window:{{}}}};vm.createContext(ctx);
vm.runInContext(fs.readFileSync({json.dumps(str(js))},'utf8'),ctx);
process.stdout.write(JSON.stringify(ctx.window.STUDY_CONTENT.questions.filter(q=>q.type==='bug')));"""], capture_output=True, text=True, check=True).stdout
    out = []
    for q in json.loads(raw):
        if q["id"] not in LEGACY_FIXES:
            continue
        line, fix, tail, expect = LEGACY_FIXES[q["id"]]
        assert q["bug"] == [line], q["id"]
        lines = q["lines"] + ([tail.strip()] if tail else [])
        unit = "P07" if q["topic"] == "arrays" else "P08"
        out.append({"id": f"L-{q['id']}", "unit": unit, "topic": f"{unit}.{q['topic']}", "core": True, "type": "bug",
                    "prompt": re.sub(r"<[^>]+>", "", q["prompt"]).replace(" הקישו על השורה הבעייתית.", "") + " באיזו שורה הבאג?",
                    "lines": lines, "answer": line, "hint": TYPE_HINT["bug"],
                    "explanation": re.sub(r"<code>(.*?)</code>", r"`\1`", q.get("explain", "")).replace("&lt;", "<").replace("&gt;", ">"),
                    "source": f"studymode legacy/{q['id']}", "verify": [{"kind": "bugline", "fix": fix, "expect": expect}]})
    return out


def fill_run_results(questions: list[dict]) -> None:
    """Questions written with answer/expect "__RUN__" get the output of real C# (dotnet)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import csharp_runner
    todo = {}
    for q in questions:
        if q.get("answer") == "__RUN__":
            todo[q["id"]] = q["code"]
        for e in q["verify"]:
            if e.get("expect") == "__RUN__":
                todo[q["id"] + "#p"] = "\n".join(q["lines"][i] for i in q["answer"])
    res = csharp_runner.run_all(todo)
    broken = {k.split("#")[0] for k, v in res.items() if v in ("COMPILE_ERROR", "TIMEOUT") or "UNCAUGHT:" in v}
    if broken:
        print("left out (the code does not run on its own):", ", ".join(sorted(broken)))
    questions[:] = [q for q in questions if q["id"] not in broken]
    for q in questions:
        if q.get("answer") == "__RUN__":
            q["answer"] = res[q["id"]]
        for e in q["verify"]:
            if e.get("expect") == "__RUN__":
                e["expect"] = res[q["id"] + "#p"]


def main():
    questions = []
    skipped = 0
    for unit, q in load_banks():
        conv = from_bank(unit, q)
        if conv:
            questions.append(conv)
        else:
            skipped += 1
    legacy = legacy_questions() + legacy_bugs()
    questions += legacy
    questions += new_questions()
    questions += new_p01_p03()
    fill_run_results(questions)
    topics: dict[str, list[str]] = {}
    for q in questions:
        topics.setdefault(q["unit"], [])
        if q["topic"] not in topics[q["unit"]]:
            topics[q["unit"]].append(q["topic"])
    data = {
        "schema": 1, "id": "grade10-csharp", "name": "כיתה י' · C#", "code": "ORT RIMON", "language": "csharp",
        "settings": {"unlock_threshold": 0.85, "first_unit_open": "P01", "open_through": "P08", "streak": True, "stars": [0.5, 0.7, 0.85],
                     "mock_exam": {"questions": 20, "timer_minutes": 45, "timer_default_on": True}, "core_rules": None},
        "units": [{"id": u, "title": t, "topics": [{"id": tp, "title": TOPIC_TITLES.get(tp.split(".")[1], tp.split(".")[1])}
                                                    for tp in topics.get(u, [])]} for u, t in UNITS],
        "questions": questions,
    }
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(questions)} questions written ({len(legacy)} from legacy; {skipped} bank items skipped: no automatic check)")


if __name__ == "__main__":
    main()
