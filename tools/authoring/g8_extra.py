"""Grade 8 · more questions for the smaller types (object/method/parameter, ordering, multiple choice)."""
from __future__ import annotations

import random

from common import Bank, py


def extra(b: Bank):
    for line in ['t.backward(25)', 't.pensize(3)', 't.left(72)', 't.color("green")', 't.shape("circle")', 'leo.forward(15)']:
        obj, rest = line.split(".", 1)
        meth, param = rest.split("(", 1)
        param = param.rstrip(")")
        b.add("SP02", "SP02.object", "opm", "בשורת הקוד הזו, מה האובייקט, מה הפעולה ומה הפרמטר?",
              "האובייקט לפני הנקודה, הפעולה אחריה, והפרמטר בתוך הסוגריים.",
              f"`{obj}` הוא האובייקט, `{meth}` היא הפעולה, ו־`{param}` הוא הפרמטר.",
              [{"kind": "ast_call"}], code=line,
              slots=[{"key": "object", "label": "האובייקט"}, {"key": "method", "label": "הפעולה"}, {"key": "parameter", "label": "הפרמטר"}],
              options=[obj, meth, param, f"{obj}.{meth}"], answer={"object": obj, "method": meth, "parameter": param})

    orders = [
        ("SP03", "SP03.vars", "סדרו תוכנית שמחשבת שטח של מלבן 4 על 6 ומדפיסה אותו.",
         ["w = 4", "h = 6", "area = w * h", "print(area)"], "24"),
        ("SP03", "SP03.input", "סדרו תוכנית שקולטת שני מספרים ומדפיסה את הסכום (קלט: 3 ואחר כך 9).",
         ["a = int(input())", "b = int(input())", "s = a + b", "print(s)"], "12", ["3", "9"]),
        ("SP04", "SP04.if", "סדרו תוכנית שמדפיסה big למספר גדול מ־100 ו־small אחרת (קלט: 150).",
         ["n = int(input())", "if n > 100:", "    print(\"big\")", "else:", "    print(\"small\")"], "big", ["150"]),
        ("SP05", "SP05.count", "סדרו תוכנית שמחשבת את סכום המספרים 1 עד 10.",
         ["total = 0", "for i in range(1, 11):", "    total = total + i", "print(total)"], "55"),
        ("SP01", "SP01.func", "סדרו תוכנית שמגדירה פונקציה שמדפיסה *** וקוראת לה פעמיים.",
         ["def stars():", "    print(\"***\")", "stars()", "stars()"], "***\n***"),
    ]
    for item in orders:
        unit, topic, prompt, lines, expect = item[:5]
        stdin = item[5] if len(item) > 5 else None
        rnd = random.Random(prompt)
        idx = list(range(len(lines)))
        while idx == sorted(idx):
            rnd.shuffle(idx)
        shown = [lines[i] for i in idx]
        used, answer = set(), []
        for l in lines:
            i = next(i for i, x in enumerate(shown) if x == l and i not in used)
            used.add(i); answer.append(i)
        e = {"kind": "parsons", "expect": expect}
        if stdin:
            e["stdin"] = stdin
        b.add(unit, topic, "parsons", prompt, "מה חייב להיות ראשון? קלט ואתחול לפני החישוב, והדפסה בסוף.",
              "הסדר: קודם יוצרים את המשתנים, אחר כך מחשבים, ובסוף מדפיסים.", [e], lines=shown, answer=answer,
              **({"stdin": stdin} if stdin else {}))

    mcqs = [
        ("SP01", "SP01.print", "איזו שורה מדפיסה בדיוק: `Hello, World`", "Hello, World",
         ['print("Hello, World")', 'print("Hello", "World")', 'print("Hello" + "World")', 'print(Hello, World)'],
         "פסיק בתוך המרכאות הוא חלק מהטקסט. פסיק בין ערכים ב־`print` מוסיף רווח ולא פסיק."),
        ("SP03", "SP03.divmod", "איזה ביטוי נותן את ספרת העשרות של `n = 572`?", "7",
         ["n // 10 % 10", "n % 10", "n // 100", "n % 100"], "`n // 10` הוא 57, ו־`% 10` לוקח ממנו את 7."),
        ("SP03", "SP03.types", "איזו שורה מדפיסה `10`?", "10",
         ['print(int("5") * 2)', 'print("5" * 2)', 'print("5" + "5")', 'print(5 / 0.5)'], "`int(\"5\")` הוא המספר 5, וכפול 2 נותן 10. `\"5\" * 2` הוא `55`."),
        ("SP04", "SP04.logic", "איזה תנאי נכון רק כש־x בין 1 ל־9 (כולל)? (x = 10 צריך לתת False)", "False",
         ["x >= 1 and x <= 9", "x >= 1 or x <= 9", "x > 1 and x < 9", "not x > 1"], "צריך ששני הגבולות יתקיימו יחד, וכולל הקצוות: `and` עם `>=` ו־`<=`."),
        ("SP05", "SP05.for", "איזו לולאה מדפיסה 2, 4, 6, 8 (כל מספר בשורה)?", "2\n4\n6\n8",
         ["for i in range(2, 10, 2):\n    print(i)", "for i in range(2, 8, 2):\n    print(i)", "for i in range(1, 5):\n    print(i * 2 + 1)", "for i in range(4):\n    print(i * 2)"],
         "`range(2, 10, 2)` נותן 2, 4, 6, 8: עוצר לפני 10."),
    ]
    for unit, topic, prompt, expect, opts, why in mcqs:
        if topic == "SP04.logic":
            variants = {o: f"x = 10\nprint({o})" for o in opts}
            cases = [{"expect": py(f"x = {v}\nprint({opts[0]})"), "code_prefix": v} for v in (0, 1, 5, 9, 10)]
            b.add(unit, topic, "mcq", prompt, "בדקו את מקרי הגבול: 1, 9, 0 ו־10.", why,
                  [{"kind": "options", "cases": [{"expect": py(f"x = {v}\nprint({opts[0]})"), "stdin": [str(v)]} for v in (0, 1, 5, 9, 10)],
                    "variants": {o: f"x = int(input())\nprint({o})" for o in opts}}],
                  options=opts, answer=opts[0], code_options=True)
            continue
        b.add(unit, topic, "mcq", prompt, "נסו כל אפשרות בראש ובדקו מה היא מדפיסה בדיוק.", why,
              [{"kind": "options", "expect": expect, "variants": {o: (f"n = 572\nprint({o})" if topic == "SP03.divmod" else o) for o in opts}}],
              options=opts, answer=opts[0], code_options=True)
