"""Grade 8 · SP03 (variables, types, input, // and %, math), SP04 (conditions), SP05 (loops)."""
from __future__ import annotations

import random

from common import Bank, py, py_error, tstate


def sp03(b: Bank):
    U = "SP03"
    rnd = random.Random(3)
    # ---- what is the value? arithmetic with // and %
    for _ in range(10):
        a, d = rnd.randint(11, 60), rnd.choice([2, 3, 4, 5, 6, 7, 10])
        op = rnd.choice(["//", "%"])
        code = f"a = {a}\nb = {d}\nx = a {op} b"
        ans = py(code + "\nprint(x)")
        word = "מנה" if op == "//" else "שארית"
        b.add(U, "SP03.divmod", "value", "מה הערך של `x` בסוף?", "`//` נותן כמה פעמים b נכנס ב־a, ו־`%` נותן מה נשאר.",
              f"{a} ÷ {d} הוא {a // d} ושארית {a % d}. `{op}` נותן את ה{word}: {ans}.",
              [{"kind": "value", "expr": "x"}], code=code, answer=ans, ask_label="הערך של `x`:")
    # ---- digits with // and %
    for n in (47, 305, 1289, 860, 72):
        code = f"n = {n}\nprint(n % 10)\nprint(n // 10)\nprint(n // 10 % 10)"
        b.add(U, "SP03.divmod", "output", "מה יודפס?", "`% 10` נותן את ספרת האחדות, ו־`// 10` מוחק אותה.",
              f"{n} % 10 הוא ספרת האחדות, {n} // 10 מוחק אותה, ו־`n // 10 % 10` נותן את ספרת העשרות.",
              [{"kind": "stdout"}], code=code, answer=py(code))
    # ---- types: what does it print?
    types = [
        ('print(7 / 2)', "`/` הוא חילוק רגיל, והתוצאה תמיד float."),
        ('print(8 / 2)', "`/` תמיד מחזיר float, גם כשהחילוק יוצא שלם: `4.0`."),
        ('print(7 // 2)', "`//` הוא חילוק שלם: כמה פעמים 2 נכנס ב־7."),
        ('print(int(7.9))', "`int` חותך את החלק העשרוני ולא מעגל."),
        ('print(float(3))', "`float` הופך מספר שלם למספר עשרוני: `3.0`."),
        ('print("4" + "2")', "חיבור של שני טקסטים מצמיד אותם."),
        ('print(int("4") + int("2"))', "`int` הופך טקסט למספר, ואז החיבור הוא חיבור של מספרים."),
        ('print(str(4) + "2")', "`str` הופך את 4 לטקסט, ואז מצמידים."),
        ('print("ha" * 3)', "טקסט כפול מספר חוזר על עצמו."),
        ('x = 5\nx = x + 1\nx = x * 2\nprint(x)', "קודם 5 + 1 = 6, ואז 6 × 2 = 12."),
        ('a = 3\nb = a\na = 10\nprint(b)', "`b = a` מעתיק את הערך 3 ל־b. השינוי של a אחר כך לא משנה את b."),
        ('x = 2 + 3 * 4\nprint(x)', "כפל לפני חיבור: 3 × 4 = 12, ועוד 2."),
        ('x = (2 + 3) * 4\nprint(x)', "הסוגריים קודם: 5 × 4."),
        ('price = 30\nprice = price - price // 10\nprint(price)', "`30 // 10` הוא 3, ו־30 − 3 = 27."),
    ]
    for code, why in types:
        b.add(U, "SP03.types" if "(" in code.split("print")[-1][:7] or '"' in code else "SP03.vars", "output", "מה יודפס?",
              "מה הטיפוס של כל ערך: int, float או str?", why, [{"kind": "stdout"}], code=code, answer=py(code))
    # ---- the type of a value
    for expr, t in (("7", "int"), ("7.0", "float"), ('"7"', "str"), ("7 / 7", "float"), ("7 // 2", "int"), ("int(\"7\")", "int"), ("str(7)", "str"), ("True", "bool")):
        code = f"x = {expr}"
        opts = ["int", "float", "str", "bool"]
        b.add(U, "SP03.types", "mcq", "מה הטיפוס של `x`?", "מרכאות = str. נקודה עשרונית או `/` = float. מספר שלם = int.",
              f"`{expr}` הוא מטיפוס `{t}`.", [{"kind": "value", "expr": "type(x).__name__"}],
              code=code, options=opts, answer=t, code_options=True)
    # ---- input returns text
    inputs = [
        ("x = input()\nprint(x * 2)", ["4"], "`input()` מחזיר טקסט, וטקסט כפול 2 חוזר פעמיים: `44`."),
        ("x = int(input())\nprint(x * 2)", ["4"], "`int` הפך את הקלט למספר, ולכן 4 × 2 = 8."),
        ("a = input()\nb = input()\nprint(a + b)", ["12", "3"], "שני טקסטים מוצמדים: `123`."),
        ("a = int(input())\nb = int(input())\nprint(a + b)", ["12", "3"], "שני מספרים: 12 + 3 = 15."),
        ("name = input()\nprint(\"Hi\", name)", ["Dana"], "הפסיק מוסיף רווח: `Hi Dana`."),
        ("x = float(input())\nprint(x / 2)", ["5"], "`float` הופך את הקלט ל־5.0, וחצי ממנו 2.5."),
        ("h = int(input())\nprint(h // 60, h % 60)", ["135"], "135 דקות הן 2 שעות (135 // 60) ו־15 דקות (135 % 60)."),
    ]
    for code, stdin, why in inputs:
        b.add(U, "SP03.input", "output", "המשתמש מקליד: " + ", ואז ".join(f"`{s}`" for s in stdin) + ". מה יודפס?",
              "מה הטיפוס של הערך ש־`input()` מחזיר?", why, [{"kind": "stdout"}], code=code, stdin=stdin, answer=py(code, stdin))
    # ---- trace tables (straight-line code)
    for _ in range(8):
        a = rnd.randint(10, 40)
        d = rnd.choice([3, 4, 5, 6])
        lines = [f"a = {a}", f"b = a // {d}", f"c = a % {d}", rnd.choice(["a = b + c", "b = c - b", "c = c * 2", "a = a - b * c"]), rnd.choice(["b = a + 1", "c = c + a", "a = a // 2"])]
        code = "\n".join(lines)
        env = {}
        ask, ans = [], {}
        for i, l in enumerate(lines, 1):
            exec(l, {}, env)
            var = l.split("=")[0].strip()
            if i > 1:
                ask.append([i, var]); ans[f"{i}:{var}"] = str(env[var])
        b.add(U, "SP03.trace", "trace", "טבלת מעקב: מלאו את הערך של המשתנה שמשתנה בכל שורה.",
              "בכל שורה מחשבים את צד ימין עם הערכים הנוכחיים, ורק אז שומרים בצד שמאל.",
              "כל שורה משתמשת בערכים שהיו לפניה. " + " ".join(f"שורה {k.split(':')[0]}: `{k.split(':')[1]} = {v}`." for k, v in ans.items()),
              [{"kind": "trace"}], code=code, vars=["a", "b", "c"], ask=ask, answer=ans)
    # ---- fill: which operator?
    stories = [
        ("יש 50 עוגיות, ושמים 8 בכל קופסה. כמה קופסות מלאות יהיו?", "cookies = 50\nbox = 8\nprint(cookies [[0]] box)", "6", "//", "`//` נותן כמה פעמים 8 נכנס ב־50: 6 קופסות."),
        ("יש 50 עוגיות, ושמים 8 בכל קופסה. כמה עוגיות יישארו בחוץ?", "cookies = 50\nbox = 8\nprint(cookies [[0]] box)", "2", "%", "`%` נותן את השארית: 50 − 48 = 2."),
        ("כמה דקות שלמות יש ב־200 שניות?", "sec = 200\nprint(sec [[0]] 60)", "3", "//", "200 // 60 = 3 דקות שלמות."),
        ("האם 37 זוגי? מדפיסים את השארית בחלוקה ל־2.", "n = 37\nprint(n [[0]] 2)", "1", "%", "שארית 1 בחלוקה ל־2 = אי־זוגי."),
        ("מחיר של 3 חולצות, 45 ש\"ח כל אחת:", "price = 45\nprint(price [[0]] 3)", "135", "*", "3 חולצות כפול 45."),
        ("ממוצע של 7 ו־8:", "a = 7\nb = 8\nprint((a + b) [[0]] 2)", "7.5", "/", "ממוצע יכול לצאת לא שלם, ולכן `/`."),
    ]
    for prompt, code, out, ans, why in stories:
        opts = ["//", "%", "/", "*"]
        b.add(U, "SP03.divmod", "fill", prompt + " בחרו את האופרטור החסר.", "מה השאלה מבקשת: כמה פעמים, כמה נשאר, או תוצאה מדויקת?", why,
              [{"kind": "blanks", "expect": out}], code=code, blanks=[{"options": opts, "answer": ans}],
              option_hints={"//": "`//` נותן כמה פעמים נכנס, בלי שארית.", "%": "`%` נותן רק את השארית."})
    b.add(U, "SP03.input", "fill", "השלימו כך שהתוכנית תדפיס את סכום שני המספרים שהמשתמש מקליד (המשתמש מקליד 4 ואחר כך 5).",
          "מה `input()` מחזיר? איך הופכים אותו למספר שלם?", "`int(input())` הופך את הקלט למספר, ואז החיבור נותן 9.",
          [{"kind": "blanks", "expect": "9", "stdin": ["4", "5"]}], code="a = [[0]]\nb = [[0]]\nprint(a + b)", stdin=["4", "5"],
          blanks=[{"options": ["int(input())", "input()", "str(input())", "input(int)"], "answer": "int(input())"}],
          option_hints={"input()": "`input()` מחזיר טקסט, ו־\"4\" + \"5\" הוא 45."})
    # ---- bug hunting
    bugs = [
        (["age = input()", "print(age + 1)"], 0, "age = int(input())", ["13"], "14", "`input()` מחזיר טקסט. אי אפשר לחבר טקסט ומספר, ולכן צריך `int(...)`."),
        (["width = 5", "height = 3", "area = width * hieght", "print(area)"], 2, "area = width * height", None, "15", "שם המשתנה כתוב בשגיאת כתיב: `hieght`."),
        (["n = int(input())", "print(n % 10)", "print(n / 10 % 10)"], 2, "print(n // 10 % 10)", ["47"], "7\n4", "`/` נותן 4.7. כדי למחוק את ספרת האחדות צריך `//`."),
        (["total = 100", "total = total - 30", "print(\"total\")"], 2, "print(total)", None, "70", "במרכאות זה הטקסט total, לא המשתנה."),
        (["a = 7", "b = 2", "avg = a + b / 2", "print(avg)"], 2, "avg = (a + b) / 2", None, "4.5", "חילוק לפני חיבור. צריך סוגריים: `(a + b) / 2`."),
        (["import math", "r = 9", "print(math.sqrt(r) * 2)", "print(math.sqroot(r))"], 3, "print(math.sqrt(r))", None, "6.0\n3.0", "אין פעולה בשם `sqroot`. השם הנכון הוא `sqrt`."),
    ]
    for lines, bad, fix, stdin, expect, why in bugs:
        b.add(U, "SP03.input" if "input" in "".join(lines) else "SP03.vars", "bug", "ציד באגים: הקוד לא עובד כמו שצריך. באיזו שורה הבאג?",
              "הריצו בראש שורה אחרי שורה. איפה מתקבלת שגיאה או ערך לא נכון?", why,
              [{"kind": "bugline", "fix": fix, "expect": expect, **({"stdin": stdin} if stdin else {})}],
              lines=lines, answer=bad, **({"stdin": stdin} if stdin else {}))
    # ---- reverse engineering: which input?
    revs = [
        ("n = int(input())\nprint(n * 3)", "21", ["7", "21", "63", "18"]),
        ("n = int(input())\nprint(n % 10)", "4", ["54", "45", "40", "5"]),
        ("n = int(input())\nprint(n // 10)", "3", ["35", "53", "3", "300"]),
        ("a = input()\nprint(a + a)", "1212", ["12", "606", "1212", "24"]),
        ("m = int(input())\nprint(m // 60, m % 60)", "2 5", ["125", "205", "25", "120"]),
    ]
    for code, out, opts in revs:
        good = [o for o in opts if py(code, [o]) == out]
        assert len(good) == 1, (code, good)
        b.add(U, "SP03.input", "reverse", f"הנדסה לאחור: איזה קלט יגרום לתוכנית להדפיס `{out}`?",
              "נסו כל אפשרות: הריצו את הקוד בראש עם הקלט הזה.", f"עם הקלט `{good[0]}` התוכנית מדפיסה `{out}`. בדקו את האחרים: הם נותנים פלט אחר.",
              [{"kind": "inputs", "expect": out}], code=code, options=opts, answer=good[0])
    # ---- math
    maths = [
        ("import math\nprint(math.sqrt(25))", "`math.sqrt` מחזיר float: `5.0`."),
        ("import math\nprint(math.floor(4.7))", "`floor` מעגל כלפי מטה: 4."),
        ("import math\nprint(math.ceil(4.2))", "`ceil` מעגל כלפי מעלה: 5."),
        ("import math\nprint(math.pow(2, 3))", "`math.pow` מחזיר float: `8.0`."),
        ("import math\nprint(abs(-7))", "`abs` נותן ערך מוחלט: 7."),
    ]
    for code, why in maths:
        b.add(U, "SP03.math", "output", "מה יודפס?", "שימו לב אם התוצאה int או float.", why, [{"kind": "stdout"}], code=code, answer=py(code))
    for code, claim in (("import math\nprint(math.sqrt(49))", "7"), ("print(17 % 5)", "3"), ("print(10 % 3)", "1"), ("print(9 // 2 * 2)", "8"), ("print(-7 // 2)", "-3")):
        truth = py(code) == claim
        b.add(U, "SP03.math" if "math" in code else "SP03.divmod", "tf", f"נכון או לא נכון: הקוד מדפיס בדיוק `{claim}`.",
              "חשבו בזהירות, ושימו לב לטיפוס ולסימן.", f"הקוד מדפיס `{py(code)}`.",
              [{"kind": "stdout_claim", "claim": claim}], code=code, options=["נכון", "לא נכון"], answer="נכון" if truth else "לא נכון")


def sp04(b: Bank):
    U = "SP04"
    rnd = random.Random(4)
    # ---- booleans
    for expr in ("7 > 3", "5 == 5.0", '"5" == 5', "3 != 3", "10 >= 10", "4 < 2 or 2 < 4", "4 < 2 and 2 < 4", "not 3 > 1", "8 % 2 == 0", "7 // 2 == 3.5"):
        b.add(U, "SP04.logic" if any(w in expr for w in ("and", "or", "not")) else "SP04.compare", "value", f"מה הערך של הביטוי `{expr}`?",
              "תוצאה של השוואה היא תמיד `True` או `False`.", f"`{expr}` הוא `{py('print(' + expr + ')')}`." + (" `7 // 2` הוא חילוק שלם ונותן 3, ולא 3.5." if "//" in expr else ""),
              [{"kind": "value", "expr": expr, "code": ""}], answer=py(f"print({expr})"), ask_label="True או False:",
              accepted=[py(f"print({expr})")])
    # ---- if / elif / else outputs with inputs
    progs = [
        ('n = int(input())\nif n > 0:\n    print("positive")\nelif n < 0:\n    print("negative")\nelse:\n    print("zero")', ["-4", "0", "9"]),
        ('g = int(input())\nif g >= 90:\n    print("A")\nelif g >= 70:\n    print("B")\nelse:\n    print("C")', ["90", "89", "70", "69"]),
        ('n = int(input())\nif n % 2 == 0:\n    print("even")\nelse:\n    print("odd")', ["7", "0"]),
        ('a = int(input())\nif a > 10:\n    print("big")\nif a > 5:\n    print("medium")\nprint("done")', ["12", "7", "3"]),
        ('t = int(input())\nif t < 10 or t > 30:\n    print("stay home")\nelse:\n    print("go out")', ["10", "31", "30"]),
        ('x = int(input())\nif x > 0 and x % 5 == 0:\n    print("yes")\nelse:\n    print("no")', ["15", "-5", "12"]),
        ('x = int(input())\nif x > 0:\n    if x > 100:\n        print("huge")\n    else:\n        print("ok")\nelse:\n    print("bad")', ["150", "100", "-1"]),
    ]
    for code, ins in progs:
        for i in ins:
            out = py(code, [i])
            b.add(U, "SP04.if" if "and" not in code and " or " not in code and "    if" not in code else ("SP04.logic" if "    if" not in code else "SP04.nested"),
                  "output", f"המשתמש מקליד `{i}`. מה יודפס?",
                  "בדקו את התנאים לפי הסדר. ב־`if`/`elif`/`else` רק ענף אחד רץ. שימו לב למקרי גבול כמו `>=`.",
                  f"עם `{i}` התנאי הראשון שמתקיים מוביל לפלט `{out}`." + (" שני `if` נפרדים נבדקים שניהם." if code.count("\nif ") >= 1 and "elif" not in code and "else" not in code else ""),
                  [{"kind": "stdout"}], code=code, stdin=[i], answer=out)
    # ---- fill the comparison
    fills = [
        ('age = int(input())\nif age [[0]] 18:\n    print("adult")\nelse:\n    print("child")', [">=", ">", "<", "=="], ">=", ["18"], "adult", "בגיל 18 בדיוק כבר מבוגר, ולכן `>=` ולא `>`."),
        ('n = int(input())\nif n [[0]] 2 == 0:\n    print("even")\nelse:\n    print("odd")', ["%", "//", "/", "*"], "%", ["6"], "even", "זוגי = שארית 0 בחלוקה ל־2."),
        ('pw = input()\nif pw [[0]] "1234":\n    print("open")\nelse:\n    print("locked")', ["==", "=", "!=", ">="], "==", ["1234"], "open", "השוואה היא `==`. סימן `=` אחד הוא השמה."),
        ('x = int(input())\nif x > 0 [[0]] x < 10:\n    print("digit")\nelse:\n    print("no")', ["and", "or", "not", "=="], "and", ["15"], "no", "צריך ששני התנאים יתקיימו יחד: `and`."),
    ]
    for code, opts, ans, stdin, out, why in fills:
        # check all inputs that separate options: use several stdins via multiple verify entries
        probes = {"-3", "0", "1", "6", "9", "10", "15", "17", "18", "19", "1234", "abc"} if "pw" in code else {"-3", "0", "1", "6", "9", "10", "15", "17", "18", "19"}
        right = code.replace("[[0]]", ans)
        cases = []
        for p in sorted(probes):
            if "pw" not in code and not p.lstrip("-").isdigit():
                continue
            if py_error(right, [p]):
                continue
            cases.append({"stdin": [p], "expect": py(right, [p])})
        verify = [{"kind": "blanks", "cases": cases}]
        b.add(U, "SP04.compare" if ans not in ("and", "or") else "SP04.logic", "fill", f"השלימו את התנאי. (בדיקה: הקלט `{stdin[0]}` צריך להדפיס `{out}`.)",
              "בדקו את מקרה הגבול: מה קורה בערך שבדיוק על הגבול?", why, verify, code=code, stdin=stdin, blanks=[{"options": opts, "answer": ans}])
    # ---- bug hunting
    bugs = [
        (['n = int(input())', 'if n = 0:', '    print("zero")'], 1, 'if n == 0:', ["0"], "zero", "בתנאי משווים עם `==`. `=` הוא השמה וגורם לשגיאה."),
        (['n = int(input())', 'if n > 0', '    print("positive")'], 1, 'if n > 0:', ["5"], "positive", "חסרות נקודתיים בסוף שורת `if`."),
        (['n = int(input())', 'if n > 0:', 'print("positive")'], 2, '    print("positive")', ["5"], "positive", "הפקודה שבתוך `if` חייבת הזחה."),
        (['g = int(input())', 'if g > 60:', '    print("pass")', 'else:', '    print("fail")'], 1, 'if g >= 60:', ["60"], "pass", "ציון 60 בדיוק עובר, ולכן צריך `>=`. זה מקרה גבול."),
        (['x = int(input())', 'if x > 0 or x < 10:', '    print("digit")', 'else:', '    print("no")'], 1, 'if x > 0 and x < 10:', ["50"], "no", "עם `or` כל מספר חיובי עובר. צריך ששני התנאים יתקיימו: `and`."),
    ]
    for lines, bad, fix, stdin, expect, why in bugs:
        b.add(U, "SP04.nested" if "60" in "".join(lines) else "SP04.if", "bug", f"ציד באגים: עם הקלט `{stdin[0]}` התוכנית צריכה להדפיס `{expect}`. באיזו שורה הבאג?",
              "בדקו את התחביר (`==`, `:`, הזחה) ואת מקרי הגבול.", why,
              [{"kind": "bugline", "fix": fix, "expect": expect, "stdin": stdin}], lines=lines, answer=bad, stdin=stdin)
    # ---- reverse: which input prints...
    revs = [
        ('n = int(input())\nif n > 10:\n    print("A")\nelif n > 5:\n    print("B")\nelse:\n    print("C")', "B", ["10", "11", "5", "3"]),
        ('n = int(input())\nif n % 3 == 0 and n % 2 == 0:\n    print("yes")\nelse:\n    print("no")', "yes", ["9", "8", "12", "15"]),
        ('a = int(input())\nif not a > 0:\n    print("X")\nelse:\n    print("Y")', "X", ["0", "1", "5", "100"]),
    ]
    for code, out, opts in revs:
        good = [o for o in opts if py(code, [o]) == out]
        assert len(good) == 1, (code, good)
        b.add(U, "SP04.if", "reverse", f"הנדסה לאחור: איזה קלט יגרום לתוכנית להדפיס `{out}`?", "בדקו כל קלט מול התנאים, לפי הסדר.",
              f"רק עם `{good[0]}` מגיעים לענף שמדפיס `{out}`.", [{"kind": "inputs", "expect": out}], code=code, options=opts, answer=good[0])
    # ---- order lines
    lines = ['n = int(input())', 'if n > 0:', '    print("positive")', 'else:', '    print("not positive")']
    shown = [lines[3], lines[0], lines[4], lines[2], lines[1]]
    b.add(U, "SP04.if", "parsons", "סדרו את השורות לתוכנית שמדפיסה positive למספר חיובי, ו־not positive אחרת.",
          "קודם קולטים, אחר כך `if` ומה שבתוכו, ורק אז `else`.", "קלט ← תנאי ← הפקודה בתוך התנאי ← `else` ← הפקודה בתוך ה־`else`.",
          [{"kind": "parsons", "expect": "positive", "stdin": ["4"]}, {"kind": "parsons", "expect": "not positive", "stdin": ["0"]}],
          lines=shown, answer=[1, 4, 3, 0, 2])


def sp05(b: Bank):
    U = "SP05"
    # ---- for/range outputs
    progs = [
        "for i in range(4):\n    print(i)", "for i in range(2, 6):\n    print(i)", "for i in range(1, 10, 3):\n    print(i)",
        "for i in range(5, 0, -1):\n    print(i)", "for i in range(3):\n    print(\"Hi\")", "for i in range(0, 10, 2):\n    print(i * i)",
        "total = 0\nfor i in range(1, 5):\n    total = total + i\nprint(total)", "count = 0\nfor i in range(1, 21):\n    if i % 5 == 0:\n        count = count + 1\nprint(count)",
        "for i in range(3):\n    print(i)\nprint(\"end\")", "x = 1\nfor i in range(4):\n    x = x * 2\nprint(x)",
        "s = 0\nfor i in range(10, 0, -3):\n    s = s + i\nprint(s)", "for i in range(1, 4):\n    print(i, i * 10)",
    ]
    for code in progs:
        topic = "SP05.count" if ("total" in code or "count" in code or " s = " in code or "\ns = " in code or "x = 1" in code) else "SP05.loopif" if "if" in code else "SP05.for"
        out = py(code)
        b.add(U, topic, "output", "מה יודפס?", "`range(start, stop, step)` עוצר לפני stop. כתבו את ערכי i אחד אחרי השני.",
              "ערכי הלולאה: `" + ", ".join(py(f"for i in {code.split(' in ')[1].split(':')[0]}:\n    print(i)").split("\n")) + "`. " +
              ("הצובר מתעדכן בכל סיבוב, ומודפס רק בסוף." if topic == "SP05.count" else "בכל סיבוב מתבצע הגוף של הלולאה."),
              [{"kind": "stdout"}], code=code, answer=out)
    # ---- how many times?
    for rng in ("range(5)", "range(1, 5)", "range(0, 10, 2)", "range(10, 0, -2)", "range(3, 3)", "range(1, 11, 3)"):
        code = f"count = 0\nfor i in {rng}:\n    count = count + 1"
        ans = py(code + "\nprint(count)")
        b.add(U, "SP05.for", "value", f"כמה פעמים תרוץ הלולאה `for i in {rng}`? (מה הערך של `count` בסוף?)",
              "כתבו את ערכי i. זכרו: stop לא נכלל.", f"ערכי i: `{py(f'for i in {rng}:' + chr(10) + '    print(i, end=chr(32))') or '(אין)'}`. סך הכול {ans} פעמים.",
              [{"kind": "value", "expr": "count"}], code=code, answer=ans, ask_label="מספר הפעמים:")
    # ---- fill range bounds
    fills = [
        ("for i in range([[0]], [[1]]):\n    print(i)", "1\n2\n3\n4\n5", [["0", "1", "2"], ["5", "6", "4"]], ["1", "6"], "מתחילים ב־1, ו־stop הוא 6 כי הוא לא נכלל."),
        ("for i in range(10, [[0]], -1):\n    print(i)", "10\n9\n8\n7", [["7", "6", "8"]], ["6"], "בספירה לאחור stop לא נכלל: כדי להגיע ל־7 צריך לעצור ב־6."),
        ("for i in range(0, 20, [[0]]):\n    print(i)", "0\n5\n10\n15", [["5", "4", "1", "15"]], ["5"], "הצעד הוא ההפרש בין שני מספרים עוקבים: 5."),
        ("total = [[0]]\nfor i in range(1, 6):\n    total = total [[1]] i\nprint(total)", "15", [["0", "1", "i"], ["+", "*", "-"]], ["0", "+"], "צובר של סכום מתחיל ב־0 ומוסיפים לו את i בכל סיבוב."),
        ("total = [[0]]\nfor i in range(1, 6):\n    total = total [[1]] i\nprint(total)", "120", [["1", "0", "i"], ["*", "+", "-"]], ["1", "*"], "צובר של מכפלה מתחיל ב־1 (כפל ב־0 תמיד נותן 0)."),
        ("count = 0\nfor i in range(1, 31):\n    if i % [[0]] == 0:\n        count = count + 1\nprint(count)", "10", [["3", "10", "2", "30"]], ["3"], "בין 1 ל־30 יש 10 מספרים שמתחלקים ב־3."),
    ]
    for code, out, opts, ans, why in fills:
        b.add(U, "SP05.count" if "total" in code or "count" in code else "SP05.for", "fill", f"השלימו כך שהפלט יהיה:\n`{out.replace(chr(10), '` ↵ `')}`",
              "נסו כל אפשרות: אילו ערכים יקבל i?", why, [{"kind": "blanks", "expect": out}], code=code,
              blanks=[{"options": o, "answer": a} for o, a in zip(opts, ans)])
    # ---- bugs
    bugs = [
        (["total = 0", "for i in range(1, 5):", "    total = 0", "    total = total + i", "print(total)"], 2, "    print(i, end=\"\")", "10", "איפוס הצובר בתוך הלולאה מוחק את מה שנצבר. האיפוס צריך להיות פעם אחת, לפני הלולאה."),
        (["for i in range(1, 5):", "    print(i)"], 0, "for i in range(1, 6):", "1\n2\n3\n4\n5", "כדי להדפיס גם את 5, stop צריך להיות 6."),
        (["count = 0", "for i in range(10):", "    if i % 2 == 0:", "        count = count + 1", "    print(count)"], 4, "print(count)", "5", "ההדפסה בתוך הלולאה (בגלל ההזחה), ולכן היא רצה 10 פעמים. צריך להוציא אותה מהלולאה."),
    ]
    for lines, bad, fix, expect, why in bugs:
        if bad == 2 and "total = 0" in lines[2]:
            fix = "    pass"
        b.add(U, "SP05.count", "bug", f"ציד באגים: התוכנית אמורה להדפיס `{expect.replace(chr(10), ' ')}`. באיזו שורה הבאג?",
              "עקבו אחרי הלולאה סיבוב אחרי סיבוב. שימו לב גם להזחה.", why,
              [{"kind": "bugline", "fix": fix, "expect": expect}], lines=lines, answer=bad)
    # ---- turtle with loops: what will it draw?
    shapes = [
        ("for i in range(4):\n    t.forward(70)\n    t.left(90)", ["for i in range(4):\n    t.forward(70)\n    t.right(90)", "for i in range(3):\n    t.forward(70)\n    t.left(90)", "for i in range(4):\n    t.forward(70)\nt.left(90)"]),
        ("for i in range(3):\n    t.forward(80)\n    t.left(120)", ["for i in range(3):\n    t.forward(80)\n    t.left(90)", "for i in range(3):\n    t.forward(80)\n    t.right(120)", "for i in range(2):\n    t.forward(80)\n    t.left(120)"]),
        ("for i in range(6):\n    t.forward(40)\n    t.left(60)", ["for i in range(6):\n    t.forward(40)\n    t.left(90)", "for i in range(5):\n    t.forward(40)\n    t.left(60)", "for i in range(6):\n    t.forward(40)\n    t.right(60)"]),
        ("for i in range(4):\n    t.forward(20)\n    t.penup()\n    t.forward(10)\n    t.pendown()", ["for i in range(4):\n    t.forward(20)\n    t.forward(10)", "for i in range(3):\n    t.forward(20)\n    t.penup()\n    t.forward(10)\n    t.pendown()", "for i in range(4):\n    t.penup()\n    t.forward(20)\n    t.pendown()\n    t.forward(10)"]),
        ("for i in range(3):\n    t.forward(30)\n    t.left(90)\n    t.forward(30)\n    t.right(90)", ["for i in range(3):\n    t.forward(30)\n    t.right(90)\n    t.forward(30)\n    t.left(90)", "for i in range(2):\n    t.forward(30)\n    t.left(90)\n    t.forward(30)\n    t.right(90)", "for i in range(3):\n    t.forward(30)\n    t.left(90)\n    t.forward(30)"]),
    ]
    for code, wrongs in shapes:
        labels = ["ציור א", "ציור ב", "ציור ג", "ציור ד"]
        b.add(U, "SP05.turtle", "draw", "מה הקוד יצייר? הנקודה האפורה היא המקום שבו הצב מתחיל.",
              "כמה פעמים הלולאה רצה, ומה הצב עושה בכל סיבוב?",
              "הגוף של הלולאה חוזר בכל סיבוב. בדקו את מספר הסיבובים, את כיוון הפנייה ואת הזווית.",
              [{"kind": "draw"}], code=code, options=labels, answer=labels[0],
              option_code=dict(zip(labels, [code] + wrongs)))
    # ---- polygon loop fill
    for n in (4, 5, 6, 8):
        a = 360 // n
        opts = sorted({str(n), str(a), str(180 - a), "90"})
        if len(opts) < 3:
            continue
        b.add(U, "SP05.turtle", "fill", f"השלימו כך שיצויר מצולע משוכלל עם {n} צלעות.", "כמה סיבובים צריך? כמה מעלות בכל פנייה?",
              f"{n} צלעות = {n} סיבובים, וכל פנייה 360 ÷ {n} = {a}.",
              [{"kind": "blanks", "turtle": {"closed": True, "segments": n, "heading": 0,
                                             "drawing": tstate(f"for i in range({n}):\n    t.forward(50)\n    t.left({a})")["drawing"]}}],
              code=f"for i in range([[0]]):\n    t.forward(50)\n    t.left([[1]])",
              blanks=[{"options": sorted({str(n), str(n - 1), str(n + 1), str(a)}, key=int), "answer": str(n)},
                      {"options": sorted({str(a), str(180 - a), "90", str(n)}, key=int), "answer": str(a)}], drawing="target")
    # ---- order a counter program
    lines = ["count = 0", "for i in range(1, 11):", "    if i % 2 == 0:", "        count = count + 1", "print(count)"]
    shown = [lines[2], lines[4], lines[0], lines[3], lines[1]]
    b.add(U, "SP05.loopif", "parsons", "סדרו תוכנית שסופרת כמה מספרים זוגיים יש בין 1 ל־10 ומדפיסה את התוצאה.",
          "איפוס המונה לפני הלולאה, ההדפסה אחריה.", "מונה מתחיל ב־0 לפני הלולאה, גדל בתוך ה־`if`, ומודפס פעם אחת בסוף.",
          [{"kind": "parsons", "expect": "5"}], lines=shown, answer=[2, 4, 0, 3, 1])
    # ---- enrichment: while and nested loops
    enr = [
        ("SP05.while", "n = 1\nwhile n < 50:\n    n = n * 3\nprint(n)", "`while` חוזר כל עוד התנאי מתקיים: 1, 3, 9, 27, 81."),
        ("SP05.while", "n = 345\ns = 0\nwhile n > 0:\n    s = s + n % 10\n    n = n // 10\nprint(s)", "סכום הספרות: 5 + 4 + 3 = 12."),
        ("SP05.while", "x = 10\ncount = 0\nwhile x > 1:\n    x = x // 2\n    count = count + 1\nprint(count)", "10 ← 5 ← 2 ← 1: שלושה סיבובים."),
        ("SP05.nested", "for i in range(3):\n    for j in range(2):\n        print(i, j)", "על כל i, הלולאה הפנימית רצה פעמיים."),
        ("SP05.nested", "count = 0\nfor i in range(4):\n    for j in range(3):\n        count = count + 1\nprint(count)", "4 × 3 = 12 פעמים."),
    ]
    for topic, code, why in enr:
        b.add(U, topic, "output", "מה יודפס? (העשרה)", "עקבו אחרי הערכים סיבוב אחרי סיבוב.", why, [{"kind": "stdout"}],
              code=code, answer=py(code), enrichment=True)
