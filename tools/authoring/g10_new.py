"""New grade 10 questions: condition fill, loop fill, memory tracing, and P01-P03 basics.
Expected outputs are not hand-computed: verify.py runs every case with dotnet."""
from __future__ import annotations


def q(**kw) -> dict:
    kw.setdefault("core", True)
    return kw


READ = "int n = int.Parse(Console.ReadLine());\n"


def cond_questions() -> list[dict]:
    items = [
        # (unit, prompt, code, blanks, cases(stdin -> expected), why)
        ("P02", "השלימו כך שיודפס pass לציון 55 ומעלה, ו־fail אחרת.",
         READ + 'if (n [[0]] 55)\n    Console.WriteLine("pass");\nelse\n    Console.WriteLine("fail");',
         [([">=", ">", "<=", "=="], ">=")], {"55": "pass", "54": "fail", "90": "pass"}, "55 בדיוק עובר, ולכן `>=`."),
        ("P02", "השלימו בדיקה של מספר זוגי.",
         READ + 'if (n [[0]] 2 == 0)\n    Console.WriteLine("even");\nelse\n    Console.WriteLine("odd");',
         [(["%", "/", "*", "-"], "%")], {"4": "even", "7": "odd", "0": "even"}, "זוגי = שארית 0 בחלוקה ל־2."),
        ("P02", "השלימו בדיקה שהמספר הוא ספרה (בין 0 ל־9).",
         READ + 'if (n >= 0 [[0]] n <= 9)\n    Console.WriteLine("digit");\nelse\n    Console.WriteLine("no");',
         [(["&&", "||", "!="], "&&")], {"5": "digit", "12": "no", "-1": "no", "0": "digit"}, "שני התנאים צריכים להתקיים יחד: `&&`."),
        ("P02", "השלימו: מדפיסים weekend אם היום הוא 6 או 7.",
         READ + 'if (n == 6 [[0]] n == 7)\n    Console.WriteLine("weekend");\nelse\n    Console.WriteLine("work");',
         [(["||", "&&", "==", "!"], "||")], {"6": "weekend", "7": "weekend", "3": "work"}, "מספיק שאחד מהתנאים יתקיים: `||`."),
        ("P03", "השלימו את סדר הבדיקות כך שכל ציון יקבל את הדרגה הנכונה.",
         READ + 'if (n [[0]] 90)\n    Console.WriteLine("A");\nelse if (n >= [[1]])\n    Console.WriteLine("B");\nelse\n    Console.WriteLine("C");',
         [([">=", "<=", "=="], ">="), (["70", "90", "100"], "70")], {"95": "A", "90": "A", "80": "B", "70": "B", "69": "C"},
         "בודקים קודם את הסף הגבוה. אחרי `else` כבר ידוע שהציון מתחת ל־90."),
        ("P03", "השלימו: מדפיסים את הגדול מבין שני מספרים.",
         'int a = int.Parse(Console.ReadLine());\nint b = int.Parse(Console.ReadLine());\nif (a [[0]] b)\n    Console.WriteLine(a);\nelse\n    Console.WriteLine([[1]]);',
         [([">", "<", "=="], ">"), (["b", "a", "a + b"], "b")], {"3\n8": "8", "9\n2": "9", "5\n5": "5"}, "אם a גדול מ־b מדפיסים a, אחרת b."),
        ("P04", "השלימו כך שיודפס yes רק למספר תלת־ספרתי.",
         READ + 'if (n / 100 >= 1 [[0]] n / 1000 == 0)\n    Console.WriteLine("yes");\nelse\n    Console.WriteLine("no");',
         [(["&&", "||", "=="], "&&")], {"100": "yes", "999": "yes", "99": "no", "1000": "no"}, "תלת־ספרתי: לפחות 100 וגם פחות מ־1000."),
        ("P04", "השלימו: מדפיסים את ספרת העשרות.",
         READ + "Console.WriteLine(n [[0]] 10 [[1]] 10);",
         [(["/", "%", "*"], "/"), (["%", "/", "*"], "%")], {"352": "5", "47": "4", "8": "0"}, "`n / 10` מוחק את האחדות, ו־`% 10` לוקח את הספרה האחרונה שנשארה."),
        ("P04", "השלימו מסננת קלט: ממשיכים לבקש מספר כל עוד הוא שלילי.",
         'int n = int.Parse(Console.ReadLine());\nwhile (n [[0]] 0)\n    n = int.Parse(Console.ReadLine());\nConsole.WriteLine(n);',
         [(["<", ">", "<=", "=="], "<")], {"-3\n-1\n4": "4", "0": "0", "-5\n7": "7"}, "חוזרים כל עוד הקלט לא תקין, כלומר כל עוד הוא קטן מ־0."),
        ("P02", "השלימו: שנה מעוברת (בפשטות) היא שנה שמתחלקת ב־4.",
         READ + 'bool leap = n % 4 [[0]] 0;\nConsole.WriteLine(leap);',
         [(["==", "!=", "=", ">"], "==")], {"2024": "True", "2023": "False"}, "`==` משווה. סימן `=` אחד הוא השמה."),
    ]
    out = []
    for i, (unit, prompt, code, blanks, cases, why) in enumerate(items, 1):
        out.append(q(id=f"C-cond-{i:02d}", unit=unit, topic=f"{unit}.cond", type="cond", prompt=prompt, code=code,
                     blanks=[{"options": o, "answer": a} for o, a in blanks],
                     hint="בדקו את התנאי על מקרה הגבול: הערך שבדיוק על הקו.", explanation=why,
                     verify=[{"kind": "blanks", "cases": [{"stdin": k.split("\n"), "expect": v} for k, v in cases.items()]}]))
    return out


def loop_questions() -> list[dict]:
    items = [
        ("P06", "השלימו כך שיודפסו המספרים 1 עד 5.", "for (int i = [[0]]; i [[1]] 5; i++)\n    Console.Write(i + \" \");",
         [(["1", "0", "5"], "1"), (["<=", "<", ">="], "<=")], "1 2 3 4 5", "מתחילים ב־1, וכדי לכלול את 5 צריך `<=`."),
        ("P06", "השלימו ספירה לאחור מ־10 עד 1.", "for (int i = 10; i [[0]] 1; i[[1]])\n    Console.Write(i + \" \");",
         [([">=", ">", "<="], ">="), (["--", "++", "+= 2"], "--")], "10 9 8 7 6 5 4 3 2 1", "יורדים ב־1 בכל סיבוב, כל עוד i לפחות 1."),
        ("P06", "השלימו כך שיודפסו המספרים הזוגיים מ־0 עד 10.", "for (int i = 0; i <= 10; i [[0]])\n    Console.Write(i + \" \");",
         [(["+= 2", "++", "*= 2"], "+= 2")], "0 2 4 6 8 10", "צעד של 2."),
        ("P06", "השלימו את הצובר: סכום המספרים 1 עד 100.", "int sum = [[0]];\nfor (int i = 1; i <= 100; i++)\n    sum [[1]] i;\nConsole.WriteLine(sum);",
         [(["0", "1", "100"], "0"), (["+=", "=", "*="], "+=")], "5050", "צובר סכום מתחיל ב־0, ובכל סיבוב מוסיפים את i."),
        ("P06", "השלימו: עצרת של 5 (1·2·3·4·5).", "int f = [[0]];\nfor (int i = 1; i <= 5; i++)\n    f [[1]] i;\nConsole.WriteLine(f);",
         [(["1", "0", "5"], "1"), (["*=", "+=", "="], "*=")], "120", "צובר של מכפלה מתחיל ב־1."),
        ("P05", "השלימו: כמה פעמים אפשר לחלק את 100 ב־2 עד שמגיעים ל־1 או פחות?", "int n = 100;\nint count = 0;\nwhile (n [[0]] 1)\n{\n    n = n / 2;\n    count++;\n}\nConsole.WriteLine(count);",
         [([">", ">=", "<"], ">")], "6", "ממשיכים כל עוד n גדול מ־1: 100, 50, 25, 12, 6, 3, 1."),
        ("P05", "השלימו: סכום הספרות של 4096.", "int n = 4096;\nint sum = 0;\nwhile (n [[0]] 0)\n{\n    sum += n [[1]] 10;\n    n = n / 10;\n}\nConsole.WriteLine(sum);",
         [([">", "<", "=="], ">"), (["%", "/", "*"], "%")], "19", "כל עוד נשארו ספרות, מוסיפים את האחרונה (`% 10`) ומוחקים אותה (`/ 10`)."),
        ("P07", "השלימו מעבר על כל תאי המערך.", "int[] a = {4, 8, 15, 16};\nfor (int i = [[0]]; i [[1]] a.Length; i++)\n    Console.Write(a[i] + \" \");",
         [(["0", "1", "-1"], "0"), (["<", "<=", ">"], "<")], "4 8 15 16", "אינדקסים מ־0 עד `a.Length - 1`, ולכן `<`."),
        ("P07", "השלימו מעבר מהתא האחרון לראשון.", "int[] a = {1, 2, 3};\nfor (int i = a.Length [[0]]; i [[1]] 0; i--)\n    Console.Write(a[i]);",
         [(["- 1", "+ 1", "* 1"], "- 1"), ([">=", ">", "<"], ">=")], "321", "התא האחרון הוא `a.Length - 1`, וממשיכים עד 0 כולל."),
        ("P07", "השלימו חיפוש מקסימום.", "int[] a = {3, 9, 2, 7};\nint max = a[0];\nfor (int i = 1; i < a.Length; i++)\n    if (a[i] [[0]] max)\n        max = [[1]];\nConsole.WriteLine(max);",
         [([">", "<", "=="], ">"), (["a[i]", "i", "a.Length"], "a[i]")], "9", "מעדכנים את max כשמוצאים ערך גדול ממנו."),
        ("P08", "השלימו ספירה של האות a במחרוזת.", "string s = \"banana\";\nint count = 0;\nfor (int i = 0; i < s.[[0]]; i++)\n    if (s[i] == [[1]])\n        count++;\nConsole.WriteLine(count);",
         [(["Length", "Count", "Size"], "Length"), (["'a'", "\"a\"", "a"], "'a'")], "3", "`s[i]` הוא תו (char), ולכן משווים לתו `'a'` בגרש."),
        ("P06", "השלימו לולאה מקוננת שמדפיסה משולש כוכביות (3 שורות).", "for (int i = 1; i <= 3; i++)\n{\n    for (int j = 1; j [[0]] i; j++)\n        Console.Write(\"*\");\n    Console.WriteLine();\n}",
         [(["<=", "<", "=="], "<=")], "*\n**\n***", "בשורה i מדפיסים i כוכביות, ולכן j רץ מ־1 עד i כולל."),
    ]
    out = []
    for i, (unit, prompt, code, blanks, expect, why) in enumerate(items, 1):
        out.append(q(id=f"C-loop-{i:02d}", unit=unit, topic=f"{unit}.loopfill", type="loop", prompt=prompt, code=code,
                     blanks=[{"options": o, "answer": a} for o, a in blanks],
                     hint="בדקו את הסיבוב הראשון ואת הסיבוב האחרון של הלולאה.", explanation=why,
                     verify=[{"kind": "blanks", "expect": expect}]))
    return out


def memory_questions() -> list[dict]:
    P = "class Point\n{\n    public int X;\n    public int Y;\n\n    public Point(int x, int y)\n    {\n        X = x;\n        Y = y;\n    }\n}\n\n"
    items = [
        ("P07", "שני משתנים, מערך אחד", "int[] a = {1, 2, 3};\nint[] b = a;\nb[0] = 9;",
         {"vars": [{"name": "a", "ref": "A"}, {"name": "b", "ref": "A"}],
          "objects": [{"id": "A", "kind": "array", "type": "int[]", "cells": [9, 2, 3], "expr": "a"}]},
         ["var:b", "A[0]"], "`b = a` לא מעתיק את המערך: שני המשתנים מפנים לאותו מערך, ולכן השינוי דרך b נראה גם דרך a."),
        ("P07", "העתקה אמיתית", "int[] a = {1, 2, 3};\nint[] b = new int[3];\nfor (int i = 0; i < 3; i++)\n    b[i] = a[i];\nb[0] = 9;",
         {"vars": [{"name": "a", "ref": "A"}, {"name": "b", "ref": "B"}],
          "objects": [{"id": "A", "kind": "array", "type": "int[]", "cells": [1, 2, 3], "expr": "a"},
                      {"id": "B", "kind": "array", "type": "int[]", "cells": [9, 2, 3], "expr": "b"}]},
         ["var:b", "A[0]", "B[0]"], "`new int[3]` יוצר מערך חדש, והלולאה מעתיקה ערכים. עכשיו יש שני מערכים נפרדים."),
        ("P07", "משתנה פשוט מול מערך", "int x = 5;\nint y = x;\ny = 7;\nint[] a = {5};\nint[] b = a;\nb[0] = 7;",
         {"vars": [{"name": "x", "value": 5}, {"name": "y", "value": 7}, {"name": "a", "ref": "A"}, {"name": "b", "ref": "A"}],
          "objects": [{"id": "A", "kind": "array", "type": "int[]", "cells": [7], "expr": "a"}]},
         ["var:x", "var:y", "A[0]"], "int מועתק כערך, ולכן x נשאר 5. מערך הוא הפניה, ולכן a ו־b רואים את אותו תא."),
        ("P07", "מערך מונים", "int[] count = new int[4];\nint[] data = {1, 3, 1, 0, 1};\nfor (int i = 0; i < data.Length; i++)\n    count[data[i]]++;",
         {"vars": [{"name": "count", "ref": "C"}, {"name": "data", "ref": "D"}],
          "objects": [{"id": "C", "kind": "array", "type": "int[]", "cells": [1, 3, 0, 1], "expr": "count"},
                      {"id": "D", "kind": "array", "type": "int[]", "cells": [1, 3, 1, 0, 1], "expr": "data"}]},
         ["C[0]", "C[1]", "C[2]", "C[3]"], "כל ערך ב־data הוא אינדקס במערך המונים, ומגדילים את התא הזה ב־1."),
        ("P07", "הזזה שמאלה", "int[] a = {5, 6, 7, 8};\nfor (int i = 0; i < a.Length - 1; i++)\n    a[i] = a[i + 1];",
         {"vars": [{"name": "a", "ref": "A"}], "objects": [{"id": "A", "kind": "array", "type": "int[]", "cells": [6, 7, 8, 8], "expr": "a"}]},
         ["A[0]", "A[1]", "A[2]", "A[3]"], "כל תא מקבל את הערך שמימינו. התא האחרון לא משתנה, ולכן 8 מופיע פעמיים."),
        ("P13", "שני משתנים, עצם אחד", P + "Point p = new Point(1, 2);\nPoint q = p;\nq.X = 10;",
         {"vars": [{"name": "p", "ref": "A"}, {"name": "q", "ref": "A"}],
          "objects": [{"id": "A", "kind": "object", "type": "Point", "fields": [["X", 10], ["Y", 2]], "expr": "p"}]},
         ["var:q", "A.X"], "`q = p` מעתיק הפניה, לא עצם. יש עצם אחד, ושני המשתנים מפנים אליו."),
        ("P13", "שני עצמים", P + "Point p = new Point(1, 2);\nPoint q = new Point(1, 2);\nq.X = 10;",
         {"vars": [{"name": "p", "ref": "A"}, {"name": "q", "ref": "B"}],
          "objects": [{"id": "A", "kind": "object", "type": "Point", "fields": [["X", 1], ["Y", 2]], "expr": "p"},
                      {"id": "B", "kind": "object", "type": "Point", "fields": [["X", 10], ["Y", 2]], "expr": "q"}]},
         ["var:q", "A.X", "B.X"], "כל `new` יוצר עצם חדש. השינוי דרך q משנה רק את העצם של q."),
        ("P13", "החלפת הפניות", P + "Point p = new Point(1, 1);\nPoint q = new Point(5, 5);\nPoint tmp = p;\np = q;\nq = tmp;",
         {"vars": [{"name": "p", "ref": "B"}, {"name": "q", "ref": "A"}, {"name": "tmp", "ref": "A"}],
          "objects": [{"id": "A", "kind": "object", "type": "Point", "fields": [["X", 1], ["Y", 1]], "expr": "tmp"},
                      {"id": "B", "kind": "object", "type": "Point", "fields": [["X", 5], ["Y", 5]], "expr": "p"}]},
         ["var:p", "var:q", "var:tmp"], "מחליפים בין ההפניות, לא בין העצמים. העצמים עצמם לא זזו ולא השתנו."),
        ("P13", "null", P + "Point p = new Point(3, 4);\nPoint q = p;\np = null;",
         {"vars": [{"name": "p", "ref": None}, {"name": "q", "ref": "A"}],
          "objects": [{"id": "A", "kind": "object", "type": "Point", "fields": [["X", 3], ["Y", 4]], "expr": "q"}]},
         ["var:p", "var:q", "A.X"], "`p = null` מנתק רק את p. העצם עדיין קיים, כי q מפנה אליו."),
        ("P13", "מערך של עצמים", P + "Point[] pts = new Point[3];\npts[0] = new Point(1, 1);\npts[2] = pts[0];\npts[2].Y = 7;",
         {"vars": [{"name": "pts", "ref": "R"}],
          "objects": [{"id": "R", "kind": "array", "type": "Point[]", "cells": [{"ref": "A"}, {"ref": None}, {"ref": "A"}], "expr": "pts"},
                      {"id": "A", "kind": "object", "type": "Point", "fields": [["X", 1], ["Y", 7]], "expr": "pts[0]"}]},
         ["R[0]", "R[1]", "R[2]", "A.Y"], "במערך של עצמים כל תא הוא הפניה. תא שלא קיבל עצם הוא null. תאים 0 ו־2 מפנים לאותו עצם."),
        ("P09", "מערך שנשלח לפעולה", "static void Twice(int[] arr)\n{\n    for (int i = 0; i < arr.Length; i++)\n        arr[i] = arr[i] * 2;\n}\n\nint[] a = {1, 2, 3};\nTwice(a);",
         {"vars": [{"name": "a", "ref": "A"}], "objects": [{"id": "A", "kind": "array", "type": "int[]", "cells": [2, 4, 6], "expr": "a"}]},
         ["A[0]", "A[1]", "A[2]"], "הפעולה מקבלת הפניה לאותו מערך, ולכן השינויים בתוכה נשארים אחרי שהיא מסתיימת."),
        ("P09", "int שנשלח לפעולה", "static void Twice(int x)\n{\n    x = x * 2;\n}\n\nint n = 5;\nTwice(n);",
         {"vars": [{"name": "n", "value": 5}], "objects": []},
         ["var:n"], "int מועבר כעותק. הפעולה משנה את העותק שלה, ו־n לא משתנה."),
        ("P08", "מחרוזת חדשה", "string s = \"cat\";\nstring t = s;\nt = t + \"s\";",
         {"vars": [{"name": "s", "value": "cat"}, {"name": "t", "value": "cats"}], "objects": []},
         ["var:s", "var:t"], "מחרוזות לא משתנות במקום: `t + \"s\"` יוצר מחרוזת חדשה, ו־s נשאר `cat`."),
    ]
    out = []
    for i, (unit, title, code, memory, ask, why) in enumerate(items, 1):
        out.append(q(id=f"C-mem-{i:02d}", unit=unit, topic=f"{unit}.memory", type="memory",
                     prompt=f"מעקב אחרי זיכרון ({title}): מלאו את החסר בתמונת הזיכרון בסוף הקוד.", code=code,
                     memory=memory, ask=ask, hint="משתנה של מערך או של עצם שומר הפניה (חץ), לא את הערכים עצמם. מי עוד מפנה לאותו מקום?",
                     explanation=why, verify=[{"kind": "memory"}]))
    return out


def basics() -> list[dict]:
    outs = [
        ("P01", "int a = 7;\nint b = 2;\nConsole.WriteLine(a / b);", "שני int: חילוק שלם, 3."),
        ("P01", "double a = 7;\nint b = 2;\nConsole.WriteLine(a / b);", "אחד הצדדים double, ולכן החילוק רגיל: 3.5."),
        ("P01", "int a = 7;\nConsole.WriteLine(a % 3);", "7 = 2·3 + 1, השארית 1."),
        ("P01", "Console.WriteLine(1 + 2 + \"3\");", "משמאל לימין: 1 + 2 = 3, ואז מחברים למחרוזת: 33."),
        ("P01", "Console.WriteLine(\"1\" + 2 + 3);", "מחרוזת ראשונה, ולכן הכול מחובר כטקסט: 123."),
        ("P01", "int x = (int)7.9;\nConsole.WriteLine(x);", "המרה ל־int חותכת את החלק העשרוני."),
        ("P01", "Console.WriteLine(10 / 4 * 2);", "10 / 4 = 2 (חילוק שלם), ואז 2·2 = 4."),
        ("P01", "Console.WriteLine((double)10 / 4);", "ההמרה מתבצעת לפני החילוק: 2.5."),
        ("P02", "int x = 5;\nConsole.WriteLine(x > 3 && x < 10);", "שני התנאים מתקיימים: True."),
        ("P02", "int x = 5;\nConsole.WriteLine(!(x == 5) || x > 8);", "`!(true)` הוא false, ו־`x > 8` גם false."),
        ("P02", "int x = 12;\nif (x % 4 == 0)\n    Console.WriteLine(\"A\");\nif (x % 3 == 0)\n    Console.WriteLine(\"B\");", "שני `if` נפרדים: שניהם נבדקים, ושניהם מתקיימים."),
        ("P03", "int x = 12;\nif (x % 4 == 0)\n    Console.WriteLine(\"A\");\nelse if (x % 3 == 0)\n    Console.WriteLine(\"B\");", "`else if` נבדק רק אם התנאי הראשון נכשל."),
        ("P03", "int t = 25;\nif (t > 30)\n    Console.WriteLine(\"hot\");\nelse if (t > 20)\n    Console.WriteLine(\"warm\");\nelse\n    Console.WriteLine(\"cold\");", "25 לא מעל 30, אבל מעל 20."),
        ("P03", "char c = 'B';\nif (c >= 'A' && c <= 'Z')\n    Console.WriteLine(\"upper\");\nelse\n    Console.WriteLine(\"other\");", "תווים משווים לפי הקוד שלהם, ו־B בין A ל־Z."),
    ]
    out = []
    for i, (unit, code, why) in enumerate(outs, 1):
        out.append(q(id=f"C-basic-{i:02d}", unit=unit, topic=f"{unit}.basics", type="output", prompt="מה יודפס?", code=code,
                     answer="__RUN__", hint="שימו לב לטיפוסים (int מול double) ולסדר הפעולות.", explanation=why,
                     verify=[{"kind": "stdout"}]))
    return out


def fill_questions() -> list[dict]:
    items = [
        ("P01", "השלימו כך שהממוצע יחושב עם שבר.", "int a = 7, b = 8;\ndouble avg = [[0]] / 2;\nConsole.WriteLine(avg);",
         [(["(double)(a + b)", "(a + b)", "(int)(a + b)"], "(double)(a + b)")], "7.5", "בלי המרה ל־double החילוק הוא חילוק שלמים ונותן 7."),
        ("P01", "השלימו קליטה של מספר שלם (המשתמש מקליד 12).", "int n = [[0]](Console.ReadLine());\nConsole.WriteLine(n * 2);",
         [(["int.Parse", "double.Parse", "Convert.ToString"], "int.Parse")], "24", "`int.Parse` הופך את הטקסט שנקלט למספר שלם."),
        ("P07", "השלימו יצירה של מערך עם 5 תאים.", "int[] a = [[0]];\nConsole.WriteLine(a.Length);",
         [(["new int[5]", "new int[4]", "new int()", "int[5]"], "new int[5]")], "5", "`new int[5]` יוצר 5 תאים, וכולם מתחילים ב־0."),
        ("P07", "השלימו גישה לתא האחרון.", "int[] a = {3, 8, 1, 6};\nConsole.WriteLine(a[[[0]]]);",
         [(["a.Length - 1", "a.Length", "4", "-1"], "a.Length - 1")], "6", "האינדקס האחרון הוא `a.Length - 1`."),
        ("P08", "השלימו את התו הראשון של המחרוזת.", "string s = \"Code\";\nchar c = s[[[0]]];\nConsole.WriteLine(c);",
         [(["0", "1", "s.Length"], "0")], "C", "אינדקסים במחרוזת מתחילים ב־0."),
        ("P08", "השלימו בנייה של מחרוזת הפוכה.", "string s = \"abc\";\nstring r = \"\";\nfor (int i = 0; i < s.Length; i++)\n    r = [[0]];\nConsole.WriteLine(r);",
         [(["s[i] + r", "r + s[i]", "s[i]"], "s[i] + r")], "cba", "מוסיפים כל תו בהתחלה של r, ולכן הסדר מתהפך."),
        ("P09", "השלימו פעולה שמחזירה את הגדול מבין שניים.", "static int Max(int a, int b)\n{\n    if (a > b)\n        [[0]] a;\n    return b;\n}\n\nConsole.WriteLine(Max(4, 9) + Max(7, 2));",
         [(["return", "Console.WriteLine", "int"], "return")], "16", "`return` מחזיר ערך מהפעולה ויוצא ממנה."),
        ("P13", "השלימו בנאי שמאתחל את השדה.", "class Box\n{\n    public int Size;\n\n    public Box(int size)\n    {\n        [[0]] = size;\n    }\n}\n\nBox b = new Box(3);\nConsole.WriteLine(b.Size);",
         [(["Size", "size", "Box"], "Size")], "3", "הבנאי שומר את הפרמטר `size` בשדה `Size` של העצם."),
    ]
    out = []
    for i, (unit, prompt, code, blanks, expect, why) in enumerate(items, 1):
        out.append(q(id=f"C-fill-{i:02d}", unit=unit, topic=f"{unit}.fill", type="fill", prompt=prompt, code=code,
                     blanks=[{"options": o, "answer": a} for o, a in blanks], **({"stdin": ["12"]} if "ReadLine" in code else {}),
                     hint="נסו כל אפשרות: מה התוכנית תדפיס איתה?", explanation=why,
                     verify=[{"kind": "blanks", "expect": expect, **({"stdin": ["12"]} if "ReadLine" in code else {})}]))
    return out


def new_questions() -> list[dict]:
    return cond_questions() + loop_questions() + memory_questions() + basics() + fill_questions()
