"""Grade 10 · more P01-P03 questions, built around the mistakes seen in the first week:
int vs double division, %, string + number, casts, if vs else if, boundaries.

Answers marked "__RUN__", "__TF__", "__REV__" or "__OPT__" are filled in by real C# (dotnet)
in grade10.py; verify.py then checks every question again, including that wrong options fail.
"""
from __future__ import annotations

import random

READ = "int n = int.Parse(Console.ReadLine());\n"


def q(**kw) -> dict:
    kw.setdefault("core", True)
    return kw


def p01() -> list[dict]:
    rnd = random.Random(101)
    out: list[dict] = []
    add = out.append

    # ---- output: int vs double, %, casts
    outputs = [
        ("P01.division", "int a = 17;\nint b = 5;\nConsole.WriteLine(a / b);", "שני int: חילוק שלם. 17 ÷ 5 = 3 ושארית 2, ומודפס רק 3."),
        ("P01.division", "int a = 17;\nint b = 5;\nConsole.WriteLine(a % b);", "`%` נותן את השארית: 17 = 3·5 + 2."),
        ("P01.division", "double a = 17;\nint b = 5;\nConsole.WriteLine(a / b);", "כשאחד הצדדים double, החילוק רגיל: 3.4."),
        ("P01.division", "int a = 17;\nint b = 5;\ndouble c = a / b;\nConsole.WriteLine(c);", "החילוק `a / b` מחושב קודם, בין שני int, ולכן יוצא 3. רק אחר כך הוא נשמר ב־double, כ־3."),
        ("P01.division", "int a = 17;\nint b = 5;\ndouble c = (double)a / b;\nConsole.WriteLine(c);", "ההמרה ל־double נעשית לפני החילוק, ולכן החילוק רגיל: 3.4."),
        ("P01.division", "int a = 17;\nint b = 5;\ndouble c = (double)(a / b);\nConsole.WriteLine(c);", "הסוגריים מחשבים קודם `a / b` כחילוק שלם (3), ורק אז ממירים ל־double."),
        ("P01.division", "Console.WriteLine(7 / 2 * 2);", "משמאל לימין: 7 / 2 = 3 (חילוק שלם), ואז 3 · 2 = 6."),
        ("P01.division", "Console.WriteLine(7 * 2 / 2);", "משמאל לימין: 7 · 2 = 14, ואז 14 / 2 = 7. הסדר משנה כשיש חילוק שלם."),
        ("P01.division", "Console.WriteLine(2 / 5);", "2 קטן מ־5, ולכן בחילוק שלם יוצא 0."),
        ("P01.division", "Console.WriteLine(2 % 5);", "5 לא נכנס ב־2 אף פעם, ולכן כל ה־2 נשאר כשארית."),
        ("P01.division", "Console.WriteLine(-7 / 2);", "חילוק שלם ב־C# חותך לכיוון 0: מינוס 3.5 נחתך ל־מינוס 3."),
        ("P01.division", "Console.WriteLine(-7 % 2);", "ב־C# לשארית יש את הסימן של המספר המחולק: מינוס 1."),
        ("P01.types", "Console.WriteLine((int)9.99);", "המרה ל־int חותכת את החלק העשרוני ולא מעגלת."),
        ("P01.types", "Console.WriteLine((int)-2.7);", "חיתוך הוא לכיוון 0, ולכן מינוס 2.7 הופך למינוס 2."),
        ("P01.types", "double x = 5;\nConsole.WriteLine(x);", "double עם ערך שלם מודפס בלי נקודה: 5."),
        ("P01.types", "Console.WriteLine(1 / 2.0);", "2.0 הוא double, ולכן החילוק רגיל."),
        ("P01.concat", "Console.WriteLine(\"Sum: \" + 3 + 4);", "המחרוזת ראשונה, ולכן כל `+` הוא הצמדה של טקסט: `Sum: 34`."),
        ("P01.concat", "Console.WriteLine(\"Sum: \" + (3 + 4));", "הסוגריים מחשבים קודם 3 + 4 = 7, ורק אחר כך מצמידים."),
        ("P01.concat", "Console.WriteLine(3 + 4 + \" is the sum\");", "משמאל לימין: קודם 3 + 4 = 7 כמספרים, ואז מצמידים את הטקסט."),
        ("P01.concat", "int a = 5;\nConsole.WriteLine(\"a\" + a);", "`\"a\"` הוא טקסט והמשתנה `a` הוא 5: מודפס `a5`."),
        ("P01.concat", "Console.WriteLine('A' + 1);", "char ועוד int נותן int: הקוד של 'A' הוא 65, ועוד 1 זה 66."),
        ("P01.concat", "Console.WriteLine(\"A\" + 1);", "מחרוזת ועוד מספר היא הצמדה: `A1`."),
    ]
    for i, (topic, code, why) in enumerate(outputs, 1):
        add(q(id=f"C-p01-out-{i:02d}", unit="P01", topic=topic, type="output", prompt="מה יודפס?", code=code, answer="__RUN__",
              hint="מה הטיפוס של כל צד? בין שני int החילוק שלם. אחרי מחרוזת, `+` מצמיד טקסט.",
              explanation=why, verify=[{"kind": "stdout"}]))

    # ---- what is the value? (digits, minutes, money)
    values = []
    for _ in range(6):
        n = rnd.randint(100, 999)
        values.append(("P01.division", f"int n = {n};\nint x = n / 10 % 10;", "x", "`n / 10` מוחק את ספרת האחדות, ו־`% 10` לוקח את הספרה האחרונה שנשארה: ספרת העשרות."))
    for m in (135, 59, 200):
        values.append(("P01.division", f"int minutes = {m};\nint h = minutes / 60;\nint rest = minutes % 60;", "rest", "`/ 60` נותן שעות שלמות, ו־`% 60` את הדקות שנשארו."))
    values += [
        ("P01.types", "int a = 9;\nint b = 2;\ndouble avg = (a + b) / 2;", "avg", "הסכום 11 ו־2 הם int, ולכן החילוק שלם (5), גם שהתוצאה נשמרת ב־double."),
        ("P01.types", "int a = 9;\nint b = 2;\ndouble avg = (a + b) / 2.0;", "avg", "2.0 הוא double, ולכן החילוק רגיל: 5.5."),
        ("P01.types", "double price = 19.9;\nint shekels = (int)price;", "shekels", "המרה ל־int חותכת: 19."),
    ]
    for i, (topic, code, expr, why) in enumerate(values, 1):
        add(q(id=f"C-p01-val-{i:02d}", unit="P01", topic=topic, type="value", prompt=f"מה הערך של `{expr}` בסוף?", code=code,
              answer="__RUN__", value_expr=expr, ask_label=f"הערך של `{expr}`:",
              hint="חשבו שלב אחרי שלב, ושימו לב מתי החילוק שלם.", explanation=why,
              verify=[{"kind": "value", "expr": expr}]))

    # ---- true / false
    tfs = [
        ("P01.division", "Console.WriteLine(10 / 4);", "2.5", "שני int: חילוק שלם, 2."),
        ("P01.division", "Console.WriteLine(10 / 4.0);", "2.5", "4.0 הוא double, ולכן החילוק רגיל."),
        ("P01.division", "Console.WriteLine(10 % 4);", "2", "10 = 2·4 + 2."),
        ("P01.types", "double d = 10 / 4;\nConsole.WriteLine(d);", "2.5", "החילוק מחושב כ־int לפני שהוא נשמר ב־double."),
        ("P01.concat", "Console.WriteLine(\"1\" + 1);", "2", "מחרוזת ועוד מספר היא הצמדה: 11."),
        ("P01.concat", "Console.WriteLine(1 + 1 + \"1\");", "21", "קודם 1 + 1 = 2, ואז מצמידים \"1\"."),
        ("P01.types", "Console.WriteLine((int)3.999);", "4", "המרה ל־int חותכת, לא מעגלת: 3."),
    ]
    for i, (topic, code, claim, why) in enumerate(tfs, 1):
        add(q(id=f"C-p01-tf-{i:02d}", unit="P01", topic=topic, type="tf", prompt=f"נכון או לא נכון: הקוד מדפיס בדיוק `{claim}`.",
              code=code, options=["נכון", "לא נכון"], answer="__TF__", claim=claim,
              hint="מה הטיפוס של כל ערך בביטוי?", explanation=why, verify=[{"kind": "stdout_claim", "claim": claim}]))

    # ---- multiple choice: which line prints ...
    mcqs = [
        ("P01.division", "איזו שורה מדפיסה `3.5`?", "3.5", ["Console.WriteLine(7 / 2.0);", "Console.WriteLine(7 / 2);", "Console.WriteLine((double)(7 / 2));", "Console.WriteLine(7 % 2);"],
         "צריך שלפחות אחד הצדדים יהיה double לפני החילוק."),
        ("P01.concat", "איזו שורה מדפיסה `Total: 15`?", "Total: 15", ["Console.WriteLine(\"Total: \" + (10 + 5));", "Console.WriteLine(\"Total: \" + 10 + 5);", "Console.WriteLine(\"Total: 10 + 5\");", "Console.WriteLine(\"Total: \" + \"10\" + \"5\");"],
         "הסוגריים מחשבים את הסכום לפני ההצמדה."),
        ("P01.division", "איזו שורה מדפיסה את ספרת האחדות של 4827?", "7", ["Console.WriteLine(4827 % 10);", "Console.WriteLine(4827 / 10);", "Console.WriteLine(4827 % 100);", "Console.WriteLine(4827 / 1000);"],
         "`% 10` הוא השארית בחלוקה ל־10, כלומר ספרת האחדות."),
    ]
    for i, (topic, prompt, expect, opts, why) in enumerate(mcqs, 1):
        add(q(id=f"C-p01-mcq-{i:02d}", unit="P01", topic=topic, type="mcq", prompt=prompt, options=opts, answer="__OPT__", code_options=True,
              hint="הריצו כל שורה בראש ובדקו מה בדיוק יודפס.", explanation=why,
              verify=[{"kind": "options", "expect": expect, "variants": {o: o for o in opts}}]))

    # ---- fill: where does the cast go?
    fills = [
        ("P01.types", "השלימו כך שיודפס הממוצע המדויק של 7 ו־8.", "int a = 7, b = 8;\nConsole.WriteLine([[0]]);",
         ["(double)(a + b) / 2", "(double)((a + b) / 2)", "(a + b) / 2", "(int)((a + b) / 2.0)"], "(double)(a + b) / 2", "7.5",
         "ההמרה צריכה לקרות לפני החילוק. `(double)((a + b) / 2)` ממיר אחרי שהחילוק השלם כבר נתן 7."),
        ("P01.division", "השלימו כך שיודפס מספר העשרות השלמות ב־n (קלט: 347).", READ + "Console.WriteLine(n [[0]] 10 [[1]] 10);",
         ["/", "%", "*"], None, "4", "`n / 10` מוחק את האחדות (34), ו־`% 10` לוקח את הספרה האחרונה (4)."),
        ("P01.input", "השלימו קליטה של מחיר עם אגורות (המשתמש מקליד 12.5).", "double price = [[0]](Console.ReadLine());\nConsole.WriteLine(price * 2);",
         ["double.Parse", "int.Parse", "Convert.ToString", "char.Parse"], "double.Parse", "25", "מחיר עם נקודה עשרונית צריך `double.Parse`. `int.Parse` לא מקבל 12.5."),
    ]
    for i, (topic, prompt, code, opts, ans, expect, why) in enumerate(fills, 1):
        stdin = ["347"] if "347" in prompt else ["12.5"] if "12.5" in prompt else None
        blanks = [{"options": opts, "answer": ans}] if ans else [{"options": ["/", "%", "*"], "answer": "/"}, {"options": ["%", "/", "*"], "answer": "%"}]
        e = {"kind": "blanks", "expect": expect}
        if stdin:
            e["stdin"] = stdin
        add(q(id=f"C-p01-fill-{i:02d}", unit="P01", topic=topic, type="fill", prompt=prompt, code=code, blanks=blanks,
              hint="נסו כל אפשרות: מה התוכנית תדפיס איתה?", explanation=why, verify=[e], **({"stdin": stdin} if stdin else {})))

    # ---- bug hunting: tap the line
    bugs = [
        ("P01.types", ["int a = 7;", "int b = 2;", "double avg = (a + b) / 2;", "Console.WriteLine(avg);"], 2, "double avg = (a + b) / 2.0;", "4.5",
         "התוכנית צריכה להדפיס 4.5", "`(a + b) / 2` הוא חילוק שלם. צריך ש־2 יהיה double: `2.0`."),
        ("P01.input", ["string s = Console.ReadLine();", "int n = s;", "Console.WriteLine(n * 2);"], 1, "int n = int.Parse(s);", "14",
         "עם הקלט 7 התוכנית צריכה להדפיס 14", "אי אפשר לשים string בתוך int. צריך להמיר עם `int.Parse`."),
        ("P01.concat", ["int a = 3;", "int b = 4;", "Console.WriteLine(\"a + b = \" + a + b);"], 2, "Console.WriteLine(\"a + b = \" + (a + b));", "a + b = 7",
         "התוכנית צריכה להדפיס `a + b = 7`", "בלי סוגריים, אחרי המחרוזת כל `+` מצמיד טקסט. יוצא `34`."),
        ("P01.division", ["int seconds = 125;", "int minutes = seconds % 60;", "int rest = seconds % 60;", "Console.WriteLine(minutes + \":\" + rest);"], 1, "int minutes = seconds / 60;", "2:5",
         "התוכנית צריכה להדפיס `2:5`", "מספר הדקות השלמות הוא `/ 60`, ולא `% 60`."),
    ]
    for i, (topic, lines, bad, fix, expect, goal, why) in enumerate(bugs, 1):
        stdin = ["7"] if "ReadLine" in lines[0] else None
        e = {"kind": "bugline", "fix": fix, "expect": expect}
        if stdin:
            e["stdin"] = stdin
        add(q(id=f"C-p01-bug-{i:02d}", unit="P01", topic=topic, type="bug", prompt=f"ציד באגים: {goal}. באיזו שורה הבאג?",
              lines=lines, answer=bad, hint="הריצו בראש שורה אחרי שורה. איפה הערך מפסיק להיות מה שצריך?", explanation=why,
              verify=[e], **({"stdin": stdin} if stdin else {})))

    # ---- reverse engineering
    revs = [
        ("P01.division", READ + "Console.WriteLine(n / 10);", "4", ["45", "4", "54", "400"]),
        ("P01.division", READ + "Console.WriteLine(n % 7);", "3", ["10", "7", "21", "4"]),
        ("P01.division", READ + "Console.WriteLine(n / 60 + \":\" + n % 60);", "1:30", ["90", "130", "60", "30"]),
    ]
    for i, (topic, code, want, opts) in enumerate(revs, 1):
        add(q(id=f"C-p01-rev-{i:02d}", unit="P01", topic=topic, type="reverse", prompt=f"הנדסה לאחור: איזה קלט יגרום לתוכנית להדפיס `{want}`?",
              code=code, options=opts, answer="__REV__", hint="נסו כל קלט: הריצו את הקוד בראש.",
              explanation=f"רק קלט אחד נותן `{want}`. בדקו את השאר: הם נותנים פלט אחר.", verify=[{"kind": "inputs", "expect": want}]))
    return out


def p02_p03() -> list[dict]:
    out: list[dict] = []
    add = out.append
    # ---- value of boolean expressions (P02)
    bools = ["5 > 3 && 2 > 4", "5 > 3 || 2 > 4", "!(5 > 3)", "7 % 2 == 1", "10 / 4 == 2.5", "3 != 3 || 4 == 4", "!(1 > 2) && 2 > 1",
             "10 >= 10", "'a' < 'b'", "\"abc\" == \"abc\""]
    for i, e in enumerate(bools, 1):
        add(q(id=f"C-p02-bool-{i:02d}", unit="P02", topic="P02.bool", type="output", prompt="מה יודפס?", code=f"Console.WriteLine({e});",
              answer="__RUN__", hint="ב־C# ערך בוליאני מודפס כ־`True` או `False`. `&&` צריך ששני הצדדים יתקיימו, ו־`||` מסתפק באחד.",
              explanation="חשבו כל צד בנפרד, ואז צרפו לפי `&&`, `||` או `!`." + (" שימו לב: `10 / 4` הוא 2 (חילוק שלם), ולכן הוא לא שווה ל־2.5." if "10 / 4" in e else ""),
              verify=[{"kind": "stdout"}]))
    # ---- if outputs with inputs (P02/P03)
    progs = [
        ("P02", "P02.if", READ + "if (n > 0)\n    Console.WriteLine(\"positive\");\nConsole.WriteLine(\"done\");", ["5", "-5"]),
        ("P02", "P02.if", READ + "if (n % 2 == 0)\n    Console.WriteLine(\"even\");\nelse\n    Console.WriteLine(\"odd\");", ["0", "-3"]),
        ("P02", "P02.if", READ + "if (n > 10 && n < 20)\n    Console.WriteLine(\"teen\");\nelse\n    Console.WriteLine(\"no\");", ["10", "15"]),
        ("P03", "P03.elseif", READ + "if (n % 3 == 0)\n    Console.WriteLine(\"A\");\nif (n % 5 == 0)\n    Console.WriteLine(\"B\");", ["15", "9"]),
        ("P03", "P03.elseif", READ + "if (n % 3 == 0)\n    Console.WriteLine(\"A\");\nelse if (n % 5 == 0)\n    Console.WriteLine(\"B\");", ["15", "10"]),
        ("P03", "P03.elseif", READ + "if (n >= 90)\n    Console.WriteLine(\"A\");\nelse if (n >= 75)\n    Console.WriteLine(\"B\");\nelse if (n >= 55)\n    Console.WriteLine(\"C\");\nelse\n    Console.WriteLine(\"F\");", ["75", "54", "90"]),
        ("P03", "P03.elseif", READ + "if (n >= 55)\n    Console.WriteLine(\"pass\");\nelse if (n >= 90)\n    Console.WriteLine(\"excellent\");", ["95"]),
        ("P03", "P03.nested", READ + "if (n > 0)\n{\n    if (n > 100)\n        Console.WriteLine(\"big\");\n    else\n        Console.WriteLine(\"small\");\n}\nelse\n    Console.WriteLine(\"not positive\");", ["100", "0"]),
    ]
    k = 0
    for unit, topic, code, ins in progs:
        for i in ins:
            k += 1
            add(q(id=f"C-p23-out-{k:02d}", unit=unit, topic=topic, type="output", prompt=f"המשתמש מקליד `{i}`. מה יודפס?", code=code, stdin=[i],
                  answer="__RUN__", hint="שני `if` נפרדים נבדקים שניהם. ב־`else if` נבדק רק עד התנאי הראשון שמתקיים. שימו לב למקרי גבול.",
                  explanation=("שני `if` נפרדים: כל אחד נבדק בלי קשר לשני." if "\nif (n % 5" in code else
                               "בשרשרת `else if` נבדקים התנאים לפי הסדר, ורק הענף הראשון שמתקיים רץ." +
                               (" כאן הסדר שגוי: 95 עובר כבר את התנאי הראשון, ולכן excellent לא יודפס אף פעם." if "excellent" in code else ""))
                  if topic == "P03.elseif" else "בדקו כל תנאי עם הערך שהוקלד, כולל מקרי גבול כמו `>` מול `>=`.",
                  verify=[{"kind": "stdout"}]))
    # ---- bugs (P02/P03)
    bugs = [
        ("P02", "P02.if", ["int n = int.Parse(Console.ReadLine());", "if (n > 0);", "    Console.WriteLine(\"positive\");"], 1, "if (n > 0)", ["-4"], "",
         "עם הקלט `-4` לא אמור להיות פלט", "נקודה־פסיק אחרי `if (...)` מסיימת את התנאי. השורה הבאה רצה תמיד."),
        ("P03", "P03.elseif", ["int g = int.Parse(Console.ReadLine());", "if (g >= 55)", "    Console.WriteLine(\"pass\");", "else if (g >= 90)", "    Console.WriteLine(\"excellent\");"], 1, "if (g >= 55 && g < 90)", ["95"], "excellent",
         "עם הקלט `95` התוכנית צריכה להדפיס `excellent`", "בשרשרת `else if` רק הענף הראשון שמתקיים רץ. 95 נעצר כבר בתנאי הראשון, ולכן excellent לא מודפס אף פעם. מתקנים את התנאי הראשון (או בודקים קודם את הסף הגבוה)."),
        ("P02", "P02.if", ["int age = int.Parse(Console.ReadLine());", "if (age > 18)", "    Console.WriteLine(\"adult\");", "else", "    Console.WriteLine(\"minor\");"], 1, "if (age >= 18)", ["18"], "adult",
         "עם הקלט `18` התוכנית צריכה להדפיס `adult`", "בגיל 18 בדיוק כבר מבוגר: צריך `>=`. זה מקרה גבול."),
    ]
    for i, (unit, topic, lines, bad, fix, stdin, expect, goal, why) in enumerate(bugs, 1):
        add(q(id=f"C-p23-bug-{i:02d}", unit=unit, topic=topic, type="bug", prompt=f"ציד באגים: {goal}. באיזו שורה הבאג?", lines=lines, answer=bad,
              stdin=stdin, hint="בדקו את התחביר (`;`, `==`) ואת מקרי הגבול.", explanation=why,
              verify=[{"kind": "bugline", "fix": fix, "expect": expect, "stdin": stdin}]))
    # ---- reverse (P03)
    revs = [
        ("P03", "P03.elseif", READ + "if (n > 10)\n    Console.WriteLine(\"A\");\nelse if (n > 5)\n    Console.WriteLine(\"B\");\nelse\n    Console.WriteLine(\"C\");", "B", ["5", "10", "11", "3"]),
        ("P03", "P03.nested", READ + "if (n % 2 == 0)\n{\n    if (n > 10)\n        Console.WriteLine(\"X\");\n    else\n        Console.WriteLine(\"Y\");\n}\nelse\n    Console.WriteLine(\"Z\");", "Y", ["12", "8", "7", "13"]),
    ]
    for i, (unit, topic, code, outp, opts) in enumerate(revs, 1):
        add(q(id=f"C-p23-rev-{i:02d}", unit=unit, topic=topic, type="reverse", prompt=f"הנדסה לאחור: איזה קלט יגרום לתוכנית להדפיס `{outp}`?",
              code=code, options=opts, answer="__REV__", rev_expect=outp, hint="בדקו כל קלט מול התנאים, לפי הסדר.",
              explanation=f"רק קלט אחד מגיע לענף שמדפיס `{outp}`.", verify=[{"kind": "inputs", "expect": outp}]))
    # ---- order the lines (P03)
    lines = ["int n = int.Parse(Console.ReadLine());", "if (n > 0)", "    Console.WriteLine(\"positive\");", "else if (n < 0)", "    Console.WriteLine(\"negative\");", "else", "    Console.WriteLine(\"zero\");"]
    shown = [lines[i] for i in (3, 6, 0, 5, 2, 1, 4)]
    answer = [shown.index(l) for l in lines]
    add(q(id="C-p23-ord-01", unit="P03", topic="P03.elseif", type="parsons",
          prompt="סדרו תוכנית שמדפיסה positive, negative או zero לפי המספר שנקלט.", lines=shown, answer=answer,
          hint="קלט ← `if` ← `else if` ← `else`. כל פקודה מופיעה מיד אחרי התנאי שלה.",
          explanation="קודם קולטים, ואז שרשרת `if` / `else if` / `else`, וכל הדפסה מתחת לתנאי שלה.",
          verify=[{"kind": "parsons", "expect": "negative", "stdin": ["-2"]}, {"kind": "parsons", "expect": "zero", "stdin": ["0"]}]))
    return out


def new_p01_p03() -> list[dict]:
    qs = p01() + p02_p03()
    resolve(qs)
    return qs


def resolve(questions: list[dict]) -> None:
    """Fill __RUN__ / __TF__ / __OPT__ / __REV__ from real dotnet runs. verify.py later checks all of it again."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import csharp_runner
    todo = {}
    for x in questions:
        stdin = "\n".join(x.get("stdin") or [])
        if x.get("answer") == "__RUN__":
            code = x["code"] + (f"\nConsole.WriteLine({x['value_expr']});" if "value_expr" in x else "")
            todo[x["id"]] = (code, stdin)
        elif x.get("answer") == "__TF__":
            todo[x["id"]] = (x["code"], stdin)
        elif x.get("answer") == "__OPT__":
            for j, o in enumerate(x["options"]):
                todo[f"{x['id']}#{j}"] = (o, "")
        elif x.get("answer") == "__REV__":
            for j, o in enumerate(x["options"]):
                todo[f"{x['id']}#{j}"] = (x["code"], o)
    res = csharp_runner.run_all(todo)
    for x in questions:
        a = x.get("answer")
        if a == "__RUN__":
            x["answer"] = res[x["id"]]
            x["accepted"] = [x["answer"]]
            x.pop("value_expr", None)
        elif a == "__TF__":
            x["answer"] = "נכון" if res[x["id"]] == x.pop("claim") else "לא נכון"
        elif a in ("__OPT__", "__REV__"):
            want = x["verify"][0]["expect"]
            hits = [o for j, o in enumerate(x["options"]) if res[f"{x['id']}#{j}"] == want]
            if len(hits) != 1:
                raise SystemExit(f"{x['id']}: {len(hits)} options give {want!r}")
            x["answer"] = hits[0]
            x.pop("rev_expect", None)
        bad = [v for k, v in res.items() if k.split("#")[0] == x["id"] and a == "__RUN__" and v in ("COMPILE_ERROR", "TIMEOUT")]
        if bad:
            raise SystemExit(f"{x['id']}: {bad}")
