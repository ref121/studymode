"""Grade 7-8 · review before the SP01-SP04 exam (Sunday 20.12.2026).

Emphasis (the teacher's request): user input and str/int conversions, and functions with the turtle.
None of the exam's own questions is copied: same skills, other numbers and drawings.
Answers are computed here by running the code (py / turtle_sim); verify.py checks every question again.
"""
from __future__ import annotations

from common import DIRS, pos_text, py, py_error, tstate

U = "REV1"
IN, FN, BA, CO = "REV1.input", "REV1.func", "REV1.basics", "REV1.cond"
HEAD = {d: v for v, d in DIRS.items()}  # "ימינה" -> 0 ...


def sig(code: str):
    return tstate(code)["drawing"]


def square(n: int, name: str = "square", turn: str = "left") -> str:
    return f"def {name}():\n" + "".join(f"    t.forward({n})\n    t.{turn}(90)\n" for _ in range(4)).rstrip("\n")


def review_input(b) -> None:
    H_IN = "`input()` מחזיר תמיד טקסט (str), גם כשמקלידים ספרות. כדי לחשב צריך להמיר עם `int(...)`."
    # ---- output: text vs number
    outs = [
        ("המשתמש מקליד `7`, לוחץ Enter, ואחר כך מקליד `3`. מה יודפס?", "x = input()\ny = input()\nprint(x + y)", ["7", "3"],
         {"10": "זו בדיוק הטעות שהשאלה בודקת: `input()` מחזיר טקסט, ו־`+` בין שני טקסטים מצמיד אותם."},
         "`x` ו־`y` הם הטקסטים `\"7\"` ו־`\"3\"`. חיבור של טקסטים מצמיד אותם: `73`."),
        ("המשתמש מקליד `7`, לוחץ Enter, ואחר כך מקליד `3`. מה יודפס?", "x = int(input())\ny = int(input())\nprint(x + y)", ["7", "3"],
         {"73": "כאן הקלט עבר המרה עם `int`, ולכן אלה מספרים ולא טקסט."},
         "`int(input())` הופך את הקלט למספר כבר כשהוא נקלט, ולכן 7 + 3 = 10."),
        ("מה יודפס?", "a = \"4\"\nb = 4\nprint(a + a + a)\nprint(b + b + b)", None,
         {"12\n12": "`a` הוא טקסט (יש מרכאות), ולכן `+` מצמיד: `444`.", "444\n444": "`b` הוא מספר (בלי מרכאות), ולכן `+` מחבר: 12."},
         "`a` הוא הטקסט `\"4\"`, ושלושה טקסטים מוצמדים: `444`. `b` הוא המספר 4, ו־4 + 4 + 4 = 12."),
        ("המשתמש מקליד `6`. מה יודפס?", "n = input()\nprint(n + n)", ["6"],
         {"12": "`n` הוא טקסט, כי לא הייתה המרה עם `int`."}, "בלי `int` הקלט נשאר טקסט, ו־`\"6\" + \"6\"` הוא `66`."),
        ("מה יודפס?", "a = int(\"3\") + int(\"4\")\nb = \"3\" + \"4\"\nprint(a, b)", None,
         {"34 34": "`int(\"3\")` הופך את הטקסט למספר 3, ולכן `a` הוא סכום של מספרים.", "7 7": "ב־`b` אין המרה: שני טקסטים מוצמדים."},
         "`a` הוא 3 + 4 = 7 (אחרי המרה למספרים). `b` הוא הצמדה של טקסטים: `34`."),
        ("מה יודפס?", "x = 7\ny = str(x) + \"0\"\nprint(y)\nprint(int(y) + 1)", None,
         {"7\n8": "`str(x)` הופך את 7 לטקסט, ו־`+ \"0\"` מצמיד אליו אפס: `70`."},
         "`str(7)` הוא הטקסט `\"7\"`, ועם `\"0\"` מקבלים `\"70\"`. `int(\"70\")` הוא המספר 70, ועוד 1 זה 71."),
        ("המשתמש מקליד `2.5`. מה יודפס?", "x = float(input())\nprint(x * 2)", ["2.5"],
         {"5": "`float` הוא מספר עשרוני, ולכן גם התוצאה מודפסת עם נקודה."}, "`float(input())` הופך את הקלט למספר עשרוני: 2.5 · 2 = `5.0`."),
        ("המשתמש מקליד `9`. מה יודפס?", "n = int(input())\nprint(n // 2, n % 2)", ["9"], {"4.5 1": "`//` הוא חילוק שלם: כמה פעמים 2 נכנס ב־9."},
         "9 ÷ 2 הוא 4 ושארית 1."),
    ]
    for prompt, code, stdin, hints, why in outs:
        kw = {"stdin": stdin} if stdin else {}
        b.add(U, IN, "output", prompt, H_IN, why, [{"kind": "stdout"}], code=code,
              answer=py(code, stdin), answer_hints=hints, **kw)

    # ---- the type of a variable
    for code, stdin, why in [
        ("x = input()", ["12"], "`input()` מחזיר תמיד טקסט, גם כשמקלידים 12."),
        ("x = int(input())", ["12"], "`int(...)` הופך את הטקסט שנקלט למספר שלם."),
        ("x = str(12)", None, "`str(...)` הופך את המספר לטקסט."),
    ]:
        kw = {"stdin": stdin} if stdin else {}
        b.add(U, IN, "mcq", ("המשתמש מקליד `12`. " if stdin else "") + "מה הטיפוס של `x`?", "מרכאות או `input()` = str. `int(...)` = מספר שלם.", why,
              [{"kind": "value", "expr": "type(x).__name__"}], code=code, options=["str", "int", "float", "bool"],
              answer=py(code + "\nprint(type(x).__name__)", stdin), code_options=True, **kw)

    # ---- true / false
    for code, claim, why in [
        ("print(\"8\" + \"2\")", "10", "שני טקסטים מוצמדים: `82`."),
        ("print(int(\"8\") + 2)", "10", "`int(\"8\")` הוא המספר 8, ו־8 + 2 = 10."),
        ("print(str(5) + \"5\")", "55", "`str(5)` הופך את המספר לטקסט `\"5\"`, ואז מצמידים עוד `\"5\"`."),
    ]:
        truth = py(code) == claim
        b.add(U, IN, "tf", f"נכון או לא נכון: הקוד מדפיס בדיוק `{claim}`.", "מרכאות = טקסט. `+` בין טקסטים מצמיד, ובין מספרים מחבר.", why,
              [{"kind": "stdout_claim", "claim": claim}], code=code, options=["נכון", "לא נכון"], answer="נכון" if truth else "לא נכון")

    # ---- which line stores the age as a number?
    opts = ["age = int(input(\"Age: \"))", "age = input(\"Age: \")", "age = int(\"Age: \")", "age = input(int(\"Age: \"))"]
    b.add(U, IN, "mcq", "רוצים לקלוט גיל ולחשב איתו (`age + 1`). איזו שורה מתאימה?", "צריך גם לקלוט מהמשתמש וגם להמיר למספר.",
          "`int(input(...))`: קודם `input` קולט טקסט, ואז `int` הופך אותו למספר. `int(\"Age: \")` מנסה להפוך את המילה Age למספר, ונכשל.",
          [{"kind": "options", "template": "{opt}\nprint(age + 1)", "stdin": ["13"], "expect": "Age: 14"}],
          options=opts, answer=opts[0], code_options=True,
          option_hints={opts[1]: "כאן הקלט נשאר טקסט, ו־`age + 1` ייכשל בשגיאה.",
                        opts[2]: "`int(\"Age: \")` מנסה להמיר את המילים עצמן למספר, ונכשל. אין כאן קליטה מהמשתמש.",
                        opts[3]: "הסדר הפוך: צריך קודם לקלוט (`input`) ורק אחר כך להמיר (`int`)."})

    # ---- bug hunting: tap the line
    bugs = [
        (["years = input()", "months = years * 12", "print(months)"], 0, "years = int(input())", ["3"], "36",
         "התוכנית אמורה להדפיס כמה חודשים יש ב־3 שנים (המשתמש מקליד `3`), אבל מודפס `333333333333`",
         "`years` הוא טקסט, ו־טקסט כפול 12 חוזר על עצמו 12 פעמים. צריך להמיר את הקלט: `int(input())`."),
        (["price = int(input())", "print(\"Total: \" + price * 2)"], 1, "print(\"Total:\", price * 2)", ["10"], "Total: 20",
         "התוכנית אמורה להדפיס `Total: 20` (המשתמש מקליד `10`), אבל היא נכשלת בשגיאה",
         "אי אפשר לחבר טקסט ומספר עם `+`. אפשר להפריד בפסיק: `print(\"Total:\", price * 2)`, או להמיר עם `str(...)`."),
        (["a = input()", "b = input()", "print(int(a + b))"], 2, "print(int(a) + int(b))", ["2", "3"], "5",
         "התוכנית אמורה להדפיס את סכום שני המספרים (המשתמש מקליד `2` ו־`3`), אבל מודפס `23`",
         "`a + b` מחושב לפני `int`, ובין שני טקסטים הוא מצמיד: `\"23\"`. צריך להמיר כל אחד לפני החיבור."),
    ]
    for lines, bad, fix, stdin, expect, goal, why in bugs:
        b.add(U, IN, "bug", f"ציד באגים: {goal}. באיזו שורה הבאג?", "באיזו שורה הערך עדיין טקסט, כשצריך מספר?", why,
              [{"kind": "bugline", "fix": fix, "expect": expect, "stdin": stdin}], lines=lines, answer=bad, stdin=stdin)

    # ---- fill in the code
    b.add(U, IN, "fill", "המשתמש מקליד את אורך הצלע של ריבוע (6). השלימו כך שיודפס ההיקף, 24.", H_IN,
          "`int(input())` הופך את הקלט למספר, ואז 6 · 4 = 24. עם `str` הטקסט היה חוזר על עצמו: `6666`.",
          [{"kind": "blanks", "expect": "24", "stdin": ["6"]}], code="side = [[0]](input())\nprint(side * 4)", stdin=["6"],
          blanks=[{"options": ["int", "str", "print", "input"], "answer": "int"}],
          option_hints={"str": "`input()` כבר מחזיר טקסט. טקסט כפול 4 יחזור על עצמו: `6666`."})
    b.add(U, IN, "fill", "התוכנית קולטת אורך (6) ורוחב (4) של מלבן, ומדפיסה את השטח ואת ההיקף. השלימו.", "שטח = אורך × רוחב. היקף = 2 × (אורך + רוחב).",
          "השטח הוא 6 · 4 = 24, וההיקף הוא 2 · (6 + 4) = 20. בלי סוגריים, `2 * l + w` מכפיל רק את האורך.",
          [{"kind": "blanks", "expect": "24\n20", "stdin": ["6", "4"]}],
          code="l = int(input())\nw = int(input())\nprint([[0]])\nprint([[1]])", stdin=["6", "4"],
          blanks=[{"options": ["l * w", "l + w", "2 * l * w"], "answer": "l * w"},
                  {"options": ["2 * (l + w)", "2 * l + w", "l * w * 2"], "answer": "2 * (l + w)"}],
          option_hints={"2 * l + w": "בלי סוגריים, הכפל קודם לחיבור: 2 · 6 + 4 = 16."})
    b.add(U, IN, "fill", "המשתמש מקליד מספר דקות (135). השלימו כך שיודפסו השעות השלמות והדקות שנשארו: `2 15`.",
          "`//` נותן כמה פעמים 60 נכנס, ו־`%` נותן כמה נשאר.", "135 = 2 · 60 + 15. לכן `m // 60` הוא 2, ו־`m % 60` הוא 15.",
          [{"kind": "blanks", "expect": "2 15", "stdin": ["135"]}],
          code="m = int(input())\nprint(m [[0]] 60, m [[1]] 60)", stdin=["135"],
          blanks=[{"options": ["//", "%", "/"], "answer": "//"}, {"options": ["%", "//", "/"], "answer": "%"}],
          option_hints={"/": "`/` נותן מספר עשרוני (2.25), ולא שעות שלמות."})

    # ---- reverse engineering
    for code, out, options in [
        ("n = int(input())\nprint(n // 7, n % 7)", "2 3", ["17", "23", "14", "27"]),
        ("s = input()\nprint(s + s)", "1212", ["12", "1212", "24", "6"]),
        ("n = int(input())\nprint(n * 2 + 1)", "15", ["7", "8", "15", "30"]),
    ]:
        right = [o for o in options if py(code, [o]) == out]
        assert len(right) == 1, (code, right)
        b.add(U, IN, "reverse", f"הנדסה לאחור: איזה קלט יגרום לתוכנית להדפיס `{out}`?", "נסו כל קלט: הריצו את הקוד בראש. שימו לב אם יש `int`.",
              f"רק הקלט `{right[0]}` נותן `{out}`. " + ("בלי `int` הקלט הוא טקסט, ו־`+` מצמיד אותו לעצמו." if "int" not in code else "בדקו את השאר: הם נותנים פלט אחר."),
              [{"kind": "inputs", "expect": out}], code=code, options=options, answer=right[0])

    # ---- trace (numbers only, after the conversion)
    code = "text = \"275\"\nn = int(text)\nh = n // 100\nr = n % 100\nn = r + h"
    b.add(U, IN, "trace", "טבלת מעקב: מלאו את הערך של המשתנה שמשתנה בכל שורה.", "אחרי `int(...)` הטקסט הופך למספר, ואפשר לחשב איתו.",
          "`int(\"275\")` הוא 275. 275 ÷ 100 הוא 2 ושארית 75. בשורה האחרונה 75 + 2 = 77.",
          [{"kind": "trace"}], code=code, vars=["n", "h", "r"], ask=[[2, "n"], [3, "h"], [4, "r"], [5, "n"]],
          answer={"2:n": "275", "3:h": "2", "4:r": "75", "5:n": "77"})


def review_func(b) -> None:
    H_F = "הגדרה (`def`) רק מלמדת את Python מה הפונקציה עושה. הקוד שבתוכה רץ רק כשקוראים לה, בכל קריאה מחדש."
    outs = [
        ("def hello():\n    print(\"Hi\")\n\nprint(\"Start\")", {"Start\nHi": "הפונקציה הוגדרה, אבל אף אחד לא קרא לה."},
         "אין קריאה ל־`hello()`, ולכן `Hi` לא מודפס אף פעם."),
        ("def line():\n    print(\"---\")\n\nprint(\"A\")\nline()\nprint(\"B\")\nline()", {"A\nB\n---": "הקוד בפונקציה רץ בדיוק במקום שבו קוראים לה."},
         "בכל קריאה ל־`line()` מודפס `---`, במקום שבו נמצאת הקריאה."),
        ("def a():\n    print(\"1\")\n\ndef b():\n    print(\"2\")\n    a()\n\nb()\na()", {"1\n2\n1": "סדר ההגדרות לא משנה. הסדר נקבע לפי הקריאות: קודם `b()`."},
         "`b()` מדפיסה 2 ואז קוראת ל־`a()` שמדפיסה 1. אחר כך `a()` שוב: 1."),
        ("def show():\n    print(\"*\")\n    print(\"**\")\n\nshow()\nprint(\"end\")\nshow()", {},
         "בכל קריאה שתי השורות של הפונקציה רצות לפי הסדר."),
    ]
    for code, hints, why in outs:
        b.add(U, FN, "output", "מה יודפס?", H_F, why, [{"kind": "stdout"}], code=code, answer=py(code), answer_hints=hints)

    # how many times is the user asked?
    code = "def ask():\n    n = input()\n    print(\"Got\", n)\n\nask()\nask()\nask()"
    b.add(U, FN, "mcq", "כמה פעמים התוכנית תבקש מהמשתמש להקליד משהו?", H_F,
          "`input()` נמצא בתוך הפונקציה, והפונקציה נקראת שלוש פעמים. בכל קריאה הקוד שבתוכה רץ מחדש, כולל `input()`.",
          [{"kind": "input_count", "option_counts": {"אף פעם": 0, "פעם אחת": 1, "פעמיים": 2, "שלוש פעמים": 3}}],
          code=code, options=["אף פעם", "פעם אחת", "פעמיים", "שלוש פעמים"], answer="שלוש פעמים",
          option_hints={"פעם אחת": "`input()` כתוב פעם אחת, אבל הוא רץ בכל קריאה לפונקציה."})
    code = "def ask():\n    n = input()\n    print(\"Got\", n)\n\nprint(\"Ready\")"
    b.add(U, FN, "mcq", "כמה פעמים התוכנית תבקש מהמשתמש להקליד משהו?", H_F,
          "הפונקציה מוגדרת, אבל אף אחד לא קורא לה, ולכן `input()` לא רץ אף פעם.",
          [{"kind": "input_count", "option_counts": {"אף פעם": 0, "פעם אחת": 1, "פעמיים": 2, "שלוש פעמים": 3}}],
          code=code, options=["אף פעם", "פעם אחת", "פעמיים", "שלוש פעמים"], answer="אף פעם",
          option_hints={"פעם אחת": "`def` רק מגדיר את הפונקציה. הקוד שבתוכה רץ רק כשקוראים לה."})

    # what does it draw?
    sq = square(40)
    main = sq + "\n\nsquare()\nt.left(90)\nsquare()"
    opts = {"ציור א": main, "ציור ב": sq + "\n\nsquare()\nt.left(180)\nsquare()",
            "ציור ג": sq + "\n\nsquare()\nt.right(90)\nsquare()", "ציור ד": sq + "\n\nsquare()"}
    b.add(U, FN, "draw", "מה הקוד יצייר? בחרו את הציור הנכון. הנקודה האפורה היא המקום שבו הצב מתחיל.", H_F + " עקבו אחרי הכיוון של הצב לפני הקריאה השנייה.",
          "הריבוע הראשון נבנה למעלה וימינה, והצב חוזר לנקודת ההתחלה ופונה ימינה. אחרי `left(90)` הוא פונה למעלה, ולכן הריבוע השני נבנה למעלה ושמאלה: שני ריבועים זה לצד זה.",
          [{"kind": "draw"}], code=main, options=list(opts), answer="ציור א", option_code=opts)
    step = "def step():\n    t.forward(30)\n    t.left(90)\n    t.forward(30)\n    t.right(90)"
    main = step + "\n\nstep()\nstep()\nstep()"
    opts = {"ציור א": step.replace("left", "X").replace("right", "left").replace("X", "right") + "\n\nstep()\nstep()\nstep()",
            "ציור ב": main, "ציור ג": step + "\n\nstep()\nstep()", "ציור ד": step + "\n\nstep()\nstep()\nstep()\nstep()"}
    b.add(U, FN, "draw", "מה הקוד יצייר? בחרו את הציור הנכון. הנקודה האפורה היא המקום שבו הצב מתחיל.", H_F,
          "כל קריאה ל־`step()` מציירת מדרגה אחת: ימינה ואז למעלה, והצב חוזר לפנות ימינה. שלוש קריאות = שלוש מדרגות שעולות ימינה.",
          [{"kind": "draw"}], code=main, options=list(opts), answer="ציור ב", option_code=opts)

    # turtle state after calls
    code = "def turn():\n    t.left(90)\n    t.left(90)\n\nturn()\nt.right(90)\nturn()"
    st = tstate(code)
    ans = DIRS[int(st["heading"]) % 360]
    b.add(U, FN, "state", "הצב מתחיל באמצע המסך ופונה ימינה. לאן הוא פונה בסוף?", H_F + " כל קריאה ל־`turn()` היא חצי סיבוב.",
          "`turn()` = שתי פניות שמאלה = 180°. ימינה ← `turn()` ← שמאלה ← `right(90)` ← למעלה ← `turn()` ← למטה.",
          [{"kind": "turtle_option", "field": "heading", "option_values": HEAD}], code=code,
          options=list(HEAD), answer=ans, drawing="after")
    code = "def go():\n    t.forward(50)\n    t.left(90)\n\ngo()\ngo()"
    st = tstate(code)
    pos = {"(50, 50)": [50, 50], "(100, 0)": [100, 0], "(50, 0)": [50, 0], "(0, 50)": [0, 50]}
    b.add(U, FN, "state", "הצב מתחיל ב־`(0, 0)` ופונה ימינה. איפה הוא נמצא בסוף?", H_F,
          "קריאה ראשונה: 50 ימינה ל־(50, 0), ופנייה למעלה. קריאה שנייה: 50 למעלה ל־(50, 50).",
          [{"kind": "turtle_option", "field": "pos", "option_values": pos}], code=code, options=list(pos),
          answer=pos_text(st["x"], st["y"]), drawing="after", code_options=True,
          option_hints={"(100, 0)": "בסוף כל קריאה הצב פונה שמאלה ב־90°, ולכן בקריאה השנייה הוא כבר הולך למעלה."})
    # true/false: a definition alone draws nothing
    code = square(60) + "\n\nt.color(\"blue\")"
    b.add(U, FN, "tf", "נכון או לא נכון: הקוד מצייר ריבוע כחול.", H_F,
          "לא נכון. הפונקציה `square` מוגדרת, אבל אין קריאה `square()`, ולכן שום דבר לא מצויר.",
          [{"kind": "turtle_claim", "claim": {"segments": 4}}], code=code, options=["נכון", "לא נכון"],
          answer="נכון" if tstate(code)["segments"] == 4 else "לא נכון")

    # bug hunting with functions
    tri_goal = {"segments": 3, "closed": True}
    bugs = [
        (["def side():", "    t.forward(70)", "t.left(120)", "side()", "side()", "side()"], 2, "    t.left(120)", tri_goal,
         "הקוד אמור לצייר משולש, אבל מתקבל קו ישר ארוך",
         "`t.left(120)` לא מוזח, ולכן הוא לא חלק מהפונקציה: הוא רץ פעם אחת בלבד, לפני הקריאות. צריך להזיח אותו."),
        (square(50).split("\n") + ["square"], 9, "square()", {"segments": 4, "closed": True},
         "הקוד אמור לצייר ריבוע, אבל לא מצויר כלום (וגם אין שגיאה)",
         "כדי לקרוא לפונקציה צריך סוגריים: `square()`. בלי סוגריים Python רק מזכיר את השם, ולא מריץ אותה."),
        (["def flag()", "    t.left(90)", "    t.forward(60)", "flag()"], 0, "def flag():", {"segments": 1, "y": 60},
         "הקוד לא רץ בכלל", "בסוף שורת `def` חייבות להיות נקודתיים: `def flag():`."),
    ]
    for lines, bad, fix, goal, what, why in bugs:
        b.add(U, FN, "bug", f"ציד באגים: {what}. באיזו שורה הבאג?", "בדקו נקודתיים, הזחה וסוגריים בקריאה לפונקציה.", why,
              [{"kind": "bugline", "fix": fix, "turtle": goal}], lines=lines, answer=bad)

    # fill: the call / the turn between calls
    tri = "def tri():\n" + "".join("    t.forward(60)\n    t.left(120)\n" for _ in range(3)).rstrip("\n")
    b.add(U, FN, "fill", "השלימו את השורה האחרונה כך שהמשולש יצויר.", "איך קוראים לפונקציה שהגדרנו?",
          "קוראים לפונקציה בשם שלה ועם סוגריים: `tri()`. בלי סוגריים היא לא רצה, ו־`def` בא רק בהגדרה.",
          [{"kind": "blanks", "turtle": {"segments": 3, "closed": True}}], code=tri + "\n\n[[0]]",
          blanks=[{"options": ["tri()", "tri", "def tri()", "t.tri()"], "answer": "tri()"}],
          option_hints={"tri": "בלי סוגריים הפונקציה לא נקראת.", "t.tri()": "`tri` היא פונקציה שלנו, לא פעולה של הצב."})
    sq = square(40)
    target = sq + "\n\nsquare()\nt.left(180)\nsquare()"
    b.add(U, FN, "fill", "רוצים לקבל את הציור שבתמונה: שני ריבועים שנוגעים רק בפינה. בכמה מעלות צריך לפנות בין הקריאות?", "הריבוע נבנה תמיד משמאל לכיוון שאליו הצב פונה. לאן הצב צריך לפנות?",
          "אחרי הריבוע הראשון הצב חוזר להתחלה ופונה ימינה. אחרי `left(180)` הוא פונה שמאלה, והריבוע השני נבנה למטה ושמאלה.",
          [{"kind": "blanks", "turtle": {"drawing": sig(target)}}], code=sq + "\n\nsquare()\nt.left([[0]])\nsquare()", drawing="target",
          blanks=[{"options": ["90", "180", "270", "360"], "answer": "180"}],
          option_hints={"360": "סיבוב שלם מחזיר את הצב לאותו כיוון, והריבוע השני יצויר בדיוק על הראשון."})

    # order the lines
    lines = ["def flag():", "    t.left(90)", "    t.forward(80)", "    t.right(90)", "    t.forward(40)", "flag()"]
    shown = [lines[i] for i in (4, 0, 5, 2, 3, 1)]
    b.add(U, FN, "parsons", "סדרו את השורות: פונקציה שמציירת דגל (עמוד למעלה ואז קו ימינה), וקריאה אליה. בתמונה: הציור שצריך לקבל.",
          "קודם `def`, אחריה השורות המוזחות לפי סדר הציור, ובסוף הקריאה.",
          "קודם מגדירים את הפונקציה: פנייה למעלה, עמוד באורך 80, פנייה ימינה וקו באורך 40. הקריאה `flag()` באה אחרי ההגדרה.",
          [{"kind": "parsons", "turtle": {"x": 40, "y": 80, "heading": 0, "segments": 2}}], lines=shown,
          answer=[shown.index(l) for l in lines], drawing="target")
    lines = ["def dash():", "    t.forward(20)", "    t.penup()", "    t.forward(10)", "    t.pendown()", "dash()"]
    shown = [lines[i] for i in (3, 0, 5, 2, 1, 4)]
    b.add(U, FN, "parsons", "סדרו את השורות: פונקציה שמציירת קו קצר ומשאירה אחריו רווח, וקריאה אליה. בתמונה: הציור שצריך לקבל.",
          "בתוך הפונקציה: קו, הרמת עט, רווח, הורדת עט. הקריאה באה אחרי ההגדרה.",
          "`dash()` מציירת 20 צעדים, מרימה את העט, עוברת 10 צעדים בלי לצייר ומורידה את העט שוב.",
          [{"kind": "parsons", "turtle": {"x": 30, "segments": 1, "pen": "down"}}], lines=shown,
          answer=[shown.index(l) for l in lines], drawing="target")


def review_basics(b) -> None:
    code = "print(\"A\")  # print(\"B\")\n# print(\"C\")\nprint(\"D\")"
    b.add(U, BA, "output", "מה יודפס?", "כל מה שאחרי `#` באותה שורה הוא הערה, ו־Python מתעלם ממנו.",
          "השורה השנייה כולה הערה, ובשורה הראשונה רק `print(\"A\")` רץ. לכן מודפסים A ו־D.",
          [{"kind": "stdout"}], code=code, answer=py(code), answer_hints={"A\nB\nC\nD": "הערה (`#`) לא רצה, גם אם כתובה בה פקודה."})
    b.add(U, BA, "opm", "בשורת הקוד הזו, מה האובייקט, מה הפעולה ומה הפרמטר?", "האובייקט כתוב לפני הנקודה, והפרמטר בתוך הסוגריים.",
          "`t` הוא הצב (האובייקט), `backward` היא הפעולה, ו־`35` הוא הפרמטר: כמה צעדים לזוז אחורה.",
          [{"kind": "ast_call"}], code="t.backward(35)",
          slots=[{"key": "object", "label": "האובייקט"}, {"key": "method", "label": "הפעולה"}, {"key": "parameter", "label": "הפרמטר"}],
          options=["t", "backward", "35", "t.backward"], answer={"object": "t", "method": "backward", "parameter": "35"})
    code = "t.right(90)\nt.right(90)\nt.left(90)\nt.right(90)"
    b.add(U, BA, "state", "הצב מתחיל באמצע המסך ופונה ימינה. לאן הוא פונה בסוף?", "עקבו אחרי כל פנייה בנפרד.",
          "ימינה ← למטה ← שמאלה ← למטה ← שמאלה. שתי פניות ימינה ואחת שמאלה מבטלות זו את זו, ונשארת פנייה ימינה אחת נוספת.",
          [{"kind": "turtle_option", "field": "heading", "option_values": HEAD}], code=code, options=list(HEAD),
          answer=DIRS[int(tstate(code)["heading"]) % 360], drawing="after")
    code = "t.forward(60)\nt.penup()\nt.forward(30)\nt.forward(30)\nt.pendown()\nt.forward(60)"
    b.add(U, BA, "tf", "נכון או לא נכון: הקוד מצייר שני קווים, עם רווח של 60 ביניהם.", "בין `penup()` ל־`pendown()` הצב זז בלי לצייר.",
          "נכון. 30 + 30 צעדים עם עט מורם הם רווח של 60, ואחריו קו שני.",
          [{"kind": "turtle_claim", "claim": {"segments": 2, "x": 180}}], code=code, options=["נכון", "לא נכון"],
          answer="נכון", drawing="after")
    b.add(U, BA, "bug", "ציד באגים: הקוד אמור לצייר משושה (6 צלעות שוות), אבל הוא לא נסגר. באיזו שורה הבאג?",
          "במשושה הצב מסתובב בסך הכול 360° בשש פניות שוות.", "360 ÷ 6 = 60, ולכן כל פנייה צריכה להיות 60°. בשורה 10 כתוב 90.",
          [{"kind": "bugline", "fix": "t.left(60)", "turtle": {"segments": 6, "closed": True}}],
          lines=["t.forward(40)", "t.left(60)"] * 4 + ["t.forward(40)", "t.left(90)", "t.forward(40)", "t.left(60)"], answer=9)
    b.add(U, BA, "bug", "ציד באגים: הקוד לא רץ, יש בו שגיאת כתיבה אחת. באיזו שורה?", "Python מבחין בין אותיות גדולות לקטנות.",
          "`PenUp` כתוב באותיות גדולות. השם הנכון הוא `penup`, כולו באותיות קטנות.",
          [{"kind": "bugline", "fix": "t.penup()", "turtle": {"segments": 2, "x": 150}}],
          lines=["t.forward(50)", "t.PenUp()", "t.forward(50)", "t.pendown()", "t.forward(50)"], answer=1)


def review_cond(b) -> None:
    H_C = "`if` בודק את התנאי. אם הוא לא מתקיים, נבדק ה־`elif`, ורק אם אף תנאי לא התקיים רץ ה־`else`."
    code = "n = int(input())\nif n % 3 == 0:\n    print(\"yes\")\nelse:\n    print(\"no\")\nprint(\"done\")"
    for stdin in (["12"], ["10"]):
        b.add(U, CO, "output", f"המשתמש מקליד `{stdin[0]}`. מה יודפס?", H_C + " השורה האחרונה לא מוזחת, ולכן היא רצה תמיד.",
              f"{stdin[0]} % 3 הוא {int(stdin[0]) % 3}, ולכן רץ הענף {'של if' if int(stdin[0]) % 3 == 0 else 'של else'}. `done` מודפס בכל מקרה.",
              [{"kind": "stdout"}], code=code, stdin=stdin, answer=py(code, stdin))
    code = ("pts = int(input())\nvip = input()\nif pts > 80 and vip == \"yes\":\n    print(\"gold\")\n"
            "elif pts > 80 or vip == \"yes\":\n    print(\"silver\")\nelse:\n    print(\"bronze\")")
    for stdin, why in ((["90", "no"], "90 > 80 מתקיים, אבל vip הוא no, ולכן ה־`and` נכשל. ב־`elif` מספיק תנאי אחד: silver."),
                       (["70", "no"], "שני התנאים נכשלים, גם ב־`and` וגם ב־`or`, ולכן רץ ה־`else`: bronze."),
                       (["85", "yes"], "שני התנאים מתקיימים, ולכן כבר ה־`if` הראשון רץ: gold. ה־`elif` לא נבדק בכלל.")):
        b.add(U, CO, "output", f"המשתמש מקליד `{stdin[0]}` ואחר כך `{stdin[1]}`. מה יודפס?", H_C + " `and` צריך ששני התנאים יתקיימו, ו־`or` מסתפק באחד.",
              why, [{"kind": "stdout"}], code=code, stdin=stdin, answer=py(code, stdin))


EXAM = [[BA, 4], [FN, 7], [IN, 7], [CO, 2]]
UNIT = {"id": U, "title": "🎯 חזרה למבחן SP01–SP04", "review": {"until": "2026-12-22", "label": "המבחן ביום ראשון 20.12", "exam": EXAM},
        "topics": [{"id": IN, "title": "קלט והמרות"}, {"id": FN, "title": "פונקציות עם הצב"},
                   {"id": BA, "title": "הדפסה, הערות ו־Turtle"}, {"id": CO, "title": "תנאים"}]}




# ---------------------------------------------------------------- more (16.12, second batch)
def more_func(b) -> None:
    H_F = "הגדרה (`def`) רק מלמדת את Python מה הפונקציה עושה. הקוד שבתוכה רץ רק כשקוראים לה, בכל קריאה מחדש."
    DRAW = "מה הקוד יצייר? בחרו את הציור הנכון. הנקודה האפורה היא המקום שבו הצב מתחיל."
    tri = "def tri():\n" + "".join("    t.forward(60)\n    t.left(120)\n" for _ in range(3)).rstrip("\n")
    for main, others, why in [
        (tri + "\n\ntri()\nt.left(180)\ntri()",
         [tri + "\n\ntri()\nt.left(90)\ntri()", tri + "\n\ntri()", tri + "\n\ntri()\nt.forward(60)\ntri()"],
         "המשולש הראשון נבנה מעל הקו ימינה, והצב חוזר להתחלה ופונה ימינה. אחרי `left(180)` הוא פונה שמאלה, והמשולש השני נבנה מתחת לקו שמאלה."),
        ("def corner():\n    t.forward(50)\n    t.right(90)\n\ncorner()\ncorner()\ncorner()\ncorner()",
         ["def corner():\n    t.forward(50)\n    t.left(90)\n\ncorner()\ncorner()\ncorner()\ncorner()",
          "def corner():\n    t.forward(50)\n    t.right(90)\n\ncorner()\ncorner()\ncorner()",
          "def corner():\n    t.forward(30)\n    t.right(90)\n\ncorner()\ncorner()\ncorner()\ncorner()"],
         "כל קריאה מציירת צלע ופונה ימינה. ארבע קריאות = ריבוע שנבנה מתחת לקו (כי הפניות ימינה)."),
        (tri + "\n\ntri()\nt.penup()\nt.forward(80)\nt.pendown()\ntri()",
         [tri + "\n\ntri()\nt.forward(80)\ntri()", tri + "\n\ntri()", tri + "\n\ntri()\nt.penup()\nt.forward(30)\nt.pendown()\ntri()"],
         "בין שתי הקריאות העט מורם, והצב עובר 80 צעדים בלי לצייר. לכן יש שני משולשים נפרדים, עם רווח ביניהם."),
    ]:
        labels = ["ציור א", "ציור ב", "ציור ג", "ציור ד"]
        codes = [main] + others
        order = [1, 0, 3, 2] if "corner" in main else [2, 3, 0, 1] if "penup" in main else [0, 1, 2, 3]
        opts = {labels[order[i]]: c for i, c in enumerate(codes)}
        opts = dict(sorted(opts.items()))
        b.add(U, FN, "draw", DRAW, H_F, why, [{"kind": "draw"}], code=main, options=list(opts),
              answer=labels[order[0]], option_code=opts)
    for code, why in [
        ("def spin():\n    t.right(90)\n\nspin()\nspin()\nspin()", "שלוש קריאות = שלוש פניות ימינה של 90°: ימינה ← למטה ← שמאלה ← למעלה."),
        ("def turn3():\n    t.left(90)\n    t.left(90)\n    t.left(90)\n\nturn3()\nt.right(90)", "`turn3()` היא שלוש פניות שמאלה (270°), כלומר הצב פונה למטה. ואז `right(90)`: שמאלה."),
    ]:
        b.add(U, FN, "state", "הצב מתחיל באמצע המסך ופונה ימינה. לאן הוא פונה בסוף?", H_F, why,
              [{"kind": "turtle_option", "field": "heading", "option_values": HEAD}], code=code, options=list(HEAD),
              answer=DIRS[int(tstate(code)["heading"]) % 360], drawing="after")
    code = "def go():\n    t.forward(30)\n    t.right(90)\n\ngo()\ngo()\ngo()"
    st = tstate(code)
    pos = {"(0, -30)": [0, -30], "(90, 0)": [90, 0], "(30, -30)": [30, -30], "(-30, 0)": [-30, 0]}
    b.add(U, FN, "state", "הצב מתחיל ב־`(0, 0)` ופונה ימינה. איפה הוא נמצא בסוף?", H_F,
          "קריאה 1: ל־`(30, 0)` ופונה למטה. קריאה 2: ל־`(30, -30)` ופונה שמאלה. קריאה 3: ל־`(0, -30)`.",
          [{"kind": "turtle_option", "field": "pos", "option_values": pos}], code=code, options=list(pos),
          answer=pos_text(st["x"], st["y"]), drawing="after", code_options=True,
          option_hints={"(90, 0)": "בסוף כל קריאה הצב פונה ימינה, ולכן הוא לא ממשיך בקו ישר."})
    code = "def stars():\n    print(\"*\")\n\ndef box():\n    stars()\n    print(\"|\")\n    stars()\n\nbox()\nprint(\"end\")"
    b.add(U, FN, "output", "מה יודפס?", H_F, "`box()` קוראת ל־`stars()`, מדפיסה `|`, וקוראת שוב ל־`stars()`. אחר כך `end`.",
          [{"kind": "stdout"}], code=code, answer=py(code))
    code = "def ask():\n    name = input()\n    print(\"Hi\", name)\n\nask()\nask()"
    b.add(U, FN, "output", "המשתמש מקליד `Dana` ואחר כך `Omer`. מה יודפס?", H_F,
          "בכל קריאה ל־`ask()` הקוד שבתוכה רץ מחדש: קולט שם ומדפיס אותו. בקריאה הראשונה Dana, ובשנייה Omer.",
          [{"kind": "stdout"}], code=code, stdin=["Dana", "Omer"], answer=py(code, ["Dana", "Omer"]))
    code = "def pair():\n    a = input()\n    b = input()\n    print(a + b)\n\npair()\npair()"
    b.add(U, FN, "mcq", "כמה פעמים התוכנית תבקש מהמשתמש להקליד משהו?", H_F,
          "בכל קריאה ל־`pair()` יש שתי קליטות, והפונקציה נקראת פעמיים: 2 · 2 = 4.",
          [{"kind": "input_count", "option_counts": {"פעמיים": 2, "שלוש פעמים": 3, "ארבע פעמים": 4, "פעם אחת": 1}}],
          code=code, options=["פעם אחת", "פעמיים", "שלוש פעמים", "ארבע פעמים"], answer="ארבע פעמים",
          option_hints={"פעמיים": "יש שתי שורות `input()`, אבל הן רצות בכל אחת משתי הקריאות."})
    tri_lines = tri.split("\n")
    lines = list(tri_lines); lines[3] = lines[3].strip()
    b.add(U, FN, "bug", "ציד באגים: הקוד לא רץ (שגיאת הזחה). באיזו שורה הבאג?", "כל השורות של הפונקציה צריכות להיות מוזחות באותה מידה.",
          "שורה 4 לא מוזחת, ולכן Python חושב שהפונקציה נגמרה. השורה שאחריה מוזחת שוב, וזו שגיאה.",
          [{"kind": "bugline", "fix": tri_lines[3], "turtle": {"segments": 3, "closed": True}}], lines=lines + ["tri()"], answer=3)
    lines = square(60).split("\n") + ["square()"]
    lines[6] = "    t.right(90)"
    b.add(U, FN, "bug", "ציד באגים: הפונקציה אמורה לצייר ריבוע, אבל הוא לא נסגר. באיזו שורה הבאג?", "בכל הפינות הצב צריך לפנות לאותו כיוון.",
          "בשורה 7 הצב פונה ימינה, ובשאר הפינות שמאלה. ריבוע נסגר רק כשכל הפניות לאותו כיוון.",
          [{"kind": "bugline", "fix": "    t.left(90)", "turtle": {"segments": 4, "closed": True}}], lines=lines, answer=6)
    lines = ["def draw_line():", "    t.forward(80)", "draw_lines()"]
    b.add(U, FN, "bug", "ציד באגים: הקוד נכשל בשגיאה `NameError`. באיזו שורה הבאג?", "השם בקריאה צריך להיות בדיוק כמו השם בהגדרה.",
          "הפונקציה הוגדרה בשם `draw_line`, אבל בקריאה כתוב `draw_lines` (עם s). Python לא מכיר את השם הזה.",
          [{"kind": "bugline", "fix": "draw_line()", "turtle": {"segments": 1, "x": 80}}], lines=lines, answer=2)
    target = "def corner():\n    t.forward(70)\n    t.left(90)\n\ncorner()\ncorner()\ncorner()\ncorner()"
    b.add(U, FN, "fill", "רוצים לקבל את הציור שבתמונה. מה חסר בתוך הפונקציה?", "לאן הצב פונה בכל פינה בציור? שימו לב איפה הריבוע ביחס לנקודת ההתחלה.",
          "הריבוע בתמונה נבנה מעל הקו, ולכן בכל פינה הצב פונה שמאלה. עם `right` הריבוע היה נבנה מתחת לקו.",
          [{"kind": "blanks", "turtle": {"drawing": sig(target)}}], drawing="target",
          code="def corner():\n    t.forward(70)\n    t.[[0]](90)\n\ncorner()\ncorner()\ncorner()\ncorner()",
          blanks=[{"options": ["left", "right", "forward", "backward"], "answer": "left"}])
    b.add(U, FN, "fill", "רוצים קו מקווקו: שני קווים קצרים עם רווח אחרי כל אחד. מה חסר?", "בזמן שהצב עובר את הרווח, העט צריך להיות למעלה.",
          "`penup()` מרים את העט, הצב עובר 20 צעדים בלי לצייר, ו־`pendown()` מוריד אותו לפני הקריאה הבאה.",
          [{"kind": "blanks", "turtle": {"segments": 2, "x": 80}}],
          code="def dash():\n    t.forward(20)\n    t.[[0]]()\n    t.forward(20)\n    t.pendown()\n\ndash()\ndash()",
          blanks=[{"options": ["penup", "pendown", "stamp", "hideturtle"], "answer": "penup"}])
    code = square(40) + "\n\nsquare()\nt.left(90)\nsquare()"
    b.add(U, FN, "tf", "נכון או לא נכון: בסוף הצב חוזר לנקודת ההתחלה.", H_F + " בסוף כל ריבוע הצב חוזר למקום שבו התחיל אותו.",
          "נכון. כל ריבוע מסתיים בנקודה שבה התחיל, ו־`left(90)` רק מסובב בלי לזוז.",
          [{"kind": "turtle_claim", "claim": {"x": 0, "y": 0}}], code=code, options=["נכון", "לא נכון"], answer="נכון", drawing="after")
    lines = ["def zig():", "    t.left(90)", "    t.forward(30)", "    t.right(90)", "    t.forward(40)", "zig()"]
    shown = [lines[i] for i in (3, 5, 1, 4, 0, 2)]
    b.add(U, FN, "parsons", "סדרו את השורות: פונקציה שמציירת מדרגה (למעלה ואז ימינה), וקריאה אליה. בתמונה: הציור שצריך לקבל.",
          "קודם `def`, אחריה השורות המוזחות לפי סדר הציור, ובסוף הקריאה.",
          "פונים למעלה, עולים 30, פונים ימינה וממשיכים 40. הקריאה `zig()` באה אחרי ההגדרה.",
          [{"kind": "parsons", "turtle": {"x": 40, "y": 30, "heading": 0, "segments": 2}}], lines=shown,
          answer=[shown.index(l) for l in lines], drawing="target")
    opts = ["square()", "def square():", "square", "t.square()"]
    b.add(U, FN, "mcq", "הפונקציה `square` כבר מוגדרת. איזו שורה תצייר את הריבוע?", "קריאה לפונקציה = השם שלה ואחריו סוגריים.",
          "`square()` קוראת לפונקציה. בלי סוגריים היא לא רצה, `def` בא רק בהגדרה, ו־`square` היא לא פעולה של הצב.",
          [{"kind": "options", "template": square(40) + "\n\n{opt}", "turtle": {"segments": 4, "closed": True}}],
          options=opts, answer=opts[0], code_options=True, code=square(40))


def more_input(b) -> None:
    H_IN = "`input()` מחזיר תמיד טקסט (str), גם כשמקלידים ספרות. כדי לחשב צריך להמיר עם `int(...)`."
    for prompt, code, stdin, why in [
        ("המשתמש מקליד `200`. מה יודפס?", "s = int(input())\nprint(s // 60, \"min\", s % 60)", ["200"], "200 = 3 · 60 + 20."),
        ("המשתמש מקליד `5`. מה יודפס?", "x = input()\ny = int(x) + int(x)\nprint(x + x, y)", ["5"], "`x + x` מצמיד טקסטים: `55`. `y` מחבר מספרים: 10."),
        ("המשתמש מקליד `Noa` ואחר כך `13`. מה יודפס?", "name = input()\nage = int(input())\nprint(name, age + 1)", ["Noa", "13"], "השם נשאר טקסט, והגיל הומר למספר: 13 + 1 = 14."),
        ("המשתמש מקליד `7`. מה יודפס?", "n = input()\nprint(n + \"1\")", ["7"], "גם `n` וגם `\"1\"` הם טקסט, ולכן הם מוצמדים: `71`."),
        ("המשתמש מקליד `4`. מה יודפס?", "n = int(input())\nprint(\"Double:\", n * 2)", ["4"], "פסיק ב־`print` מוסיף רווח בין הערכים."),
    ]:
        b.add(U, IN, "output", prompt, H_IN, why, [{"kind": "stdout"}], code=code, stdin=stdin, answer=py(code, stdin))
    for code, claim, why in [
        ("print(int(\"12\") + int(\"3\"))", "15", "שני הטקסטים הומרו למספרים: 12 + 3 = 15."),
        ("print(\"12\" + \"3\")", "15", "שני טקסטים מוצמדים: `123`."),
        ("print(str(4) + str(4))", "8", "`str(4)` הוא טקסט, ושני טקסטים מוצמדים: `44`."),
    ]:
        b.add(U, IN, "tf", f"נכון או לא נכון: הקוד מדפיס בדיוק `{claim}`.", "מרכאות או `str` = טקסט. `+` בין טקסטים מצמיד, ובין מספרים מחבר.", why,
              [{"kind": "stdout_claim", "claim": claim}], code=code, options=["נכון", "לא נכון"],
              answer="נכון" if py(code) == claim else "לא נכון")
    for lines, bad, fix, stdin, expect, goal, why in [
        (["a = int(input())", "b = input()", "print(a * b)"], 1, "b = int(input())", ["3", "4"], "12",
         "התוכנית אמורה להדפיס את המכפלה (המשתמש מקליד `3` ו־`4`), אבל מודפס `444`",
         "`b` נשאר טקסט, ומספר כפול טקסט חוזר על הטקסט. צריך להמיר גם את `b`."),
        (["km = int(input())", "m = km * 1000", "print(\"Meters: \" + m)"], 2, "print(\"Meters:\", m)", ["2"], "Meters: 2000",
         "התוכנית אמורה להדפיס `Meters: 2000` (המשתמש מקליד `2`), אבל היא נכשלת בשגיאה",
         "אי אפשר לחבר טקסט ומספר עם `+`. מפרידים בפסיק, או ממירים עם `str(m)`."),
    ]:
        b.add(U, IN, "bug", f"ציד באגים: {goal}. באיזו שורה הבאג?", "באיזו שורה הערך עדיין טקסט, כשצריך מספר?", why,
              [{"kind": "bugline", "fix": fix, "expect": expect, "stdin": stdin}], lines=lines, answer=bad, stdin=stdin)
    b.add(U, IN, "fill", "המשתמש מקליד `347`. השלימו כך שתודפס ספרת האחדות, `7`.", "איזו פעולה נותנת את השארית בחלוקה ל־10?",
          "`n % 10` הוא השארית בחלוקה ל־10, כלומר ספרת האחדות.", [{"kind": "blanks", "expect": "7", "stdin": ["347"]}],
          code="n = int(input())\nprint(n [[0]] 10)", stdin=["347"], blanks=[{"options": ["%", "//", "/", "*"], "answer": "%"}])
    for code, out, options in [("n = int(input())\nprint(n * n)", "49", ["7", "49", "24", "14"]),
                               ("s = input()\nprint(s + \"!\" + s)", "8!8", ["8", "16", "88", "4"])]:
        right = [o for o in options if py(code, [o]) == out]
        assert len(right) == 1
        b.add(U, IN, "reverse", f"הנדסה לאחור: איזה קלט יגרום לתוכנית להדפיס `{out}`?", "נסו כל קלט: הריצו את הקוד בראש.",
              f"רק הקלט `{right[0]}` נותן `{out}`.", [{"kind": "inputs", "expect": out}], code=code, options=options, answer=right[0])
    for code, why in [("x = float(\"2.5\")", "`float(...)` הופך טקסט למספר עשרוני."), ("x = \"7\" + \"7\"", "שני טקסטים מוצמדים, והתוצאה עדיין טקסט: `\"77\"`.")]:
        b.add(U, IN, "mcq", "מה הטיפוס של `x`?", "מרכאות = str. `int(...)` = מספר שלם. `float(...)` = מספר עשרוני.", why,
              [{"kind": "value", "expr": "type(x).__name__"}], code=code, options=["str", "int", "float", "bool"],
              answer=py(code + "\nprint(type(x).__name__)"), code_options=True)


def more_basics(b) -> None:
    for code, why in [
        ("print(\"A\", \"B\")\nprint(\"A\" + \"B\")", "פסיק ב־`print` מוסיף רווח בין הערכים, ו־`+` מצמיד בלי רווח."),
        ("print(\"3 + 4\")\nprint(3 + 4)", "בתוך מרכאות זה טקסט שמודפס כמו שהוא. בלי מרכאות Python מחשב: 7."),
        ("# start\nprint(\"Go\")  # move\n#print(\"Stop\")", "רק `print(\"Go\")` רץ. כל מה שאחרי `#` הוא הערה."),
    ]:
        b.add(U, BA, "output", "מה יודפס?", "מרכאות = טקסט. `#` = הערה. פסיק ב־`print` מוסיף רווח.", why,
              [{"kind": "stdout"}], code=code, answer=py(code))
    b.add(U, BA, "opm", "בשורת הקוד הזו, מה האובייקט, מה הפעולה ומה הפרמטר?", "האובייקט כתוב לפני הנקודה, והפרמטר בתוך הסוגריים.",
          "`t` הוא הצב (האובייקט), `right` היא הפעולה, ו־`45` הוא הפרמטר: בכמה מעלות לפנות.",
          [{"kind": "ast_call"}], code="t.right(45)",
          slots=[{"key": "object", "label": "האובייקט"}, {"key": "method", "label": "הפעולה"}, {"key": "parameter", "label": "הפרמטר"}],
          options=["t", "right", "45", "t.right"], answer={"object": "t", "method": "right", "parameter": "45"})
    code = "t.left(90)\nt.forward(50)\nt.left(90)\nt.left(90)"
    b.add(U, BA, "state", "הצב מתחיל באמצע המסך ופונה ימינה. לאן הוא פונה בסוף?", "עקבו אחרי כל פנייה בנפרד. `forward` לא משנה כיוון.",
          "ימינה ← למעלה ← (קדימה) ← שמאלה ← למטה.",
          [{"kind": "turtle_option", "field": "heading", "option_values": HEAD}], code=code, options=list(HEAD),
          answer=DIRS[int(tstate(code)["heading"]) % 360], drawing="after")
    code = "t.penup()\nt.forward(100)\nt.left(90)\nt.forward(50)"
    b.add(U, BA, "tf", "נכון או לא נכון: הקוד לא מצייר שום קו.", "אחרי `penup()` הצב זז בלי לצייר, עד `pendown()`.",
          "נכון. העט הורם בהתחלה ולא הורד אף פעם, ולכן הצב זז בלי לצייר.",
          [{"kind": "turtle_claim", "claim": {"segments": 0}}], code=code, options=["נכון", "לא נכון"], answer="נכון")
    lines = ["t.forward(60)", "t.left(90)", "t.forward(60)", "t.left(90)", "t.forward(40)", "t.left(90)", "t.forward(60)", "t.left(90)"]
    b.add(U, BA, "bug", "ציד באגים: הקוד אמור לצייר ריבוע, אבל הוא לא נסגר. באיזו שורה הבאג?", "בריבוע כל הצלעות שוות.",
          "בשורה 5 הצלע היא 40, ובשאר 60. בריבוע כל ארבע הצלעות באותו אורך.",
          [{"kind": "bugline", "fix": "t.forward(60)", "turtle": {"segments": 4, "closed": True}}], lines=lines, answer=4)
    rect = "t.forward(80)\nt.left(90)\nt.forward(40)\nt.left(90)\nt.forward(80)\nt.left(90)\nt.forward(40)"
    opts = {"ציור א": rect.replace("left", "right"), "ציור ב": "t.forward(60)\nt.left(90)\nt.forward(60)\nt.left(90)\nt.forward(60)\nt.left(90)\nt.forward(60)",
            "ציור ג": rect, "ציור ד": "t.forward(80)\nt.left(90)\nt.forward(40)\nt.left(90)\nt.forward(80)"}
    b.add(U, BA, "draw", "מה הקוד יצייר? בחרו את הציור הנכון. הנקודה האפורה היא המקום שבו הצב מתחיל.", "פניות שמאלה = הצורה נבנית מעל הקו.",
          "מלבן ברוחב 80 ובגובה 40, ובגלל הפניות שמאלה הוא נבנה מעל נקודת ההתחלה.",
          [{"kind": "draw"}], code=rect, options=list(opts), answer="ציור ג", option_code=opts)


def more_cond(b) -> None:
    H_C = "`if` בודק את התנאי. אם הוא לא מתקיים, נבדק ה־`elif`, ורק אם אף תנאי לא התקיים רץ ה־`else`."
    progs = [
        ("n = int(input())\nif n > 10:\n    print(\"big\")\nprint(\"ok\")", [["10"], ["11"]], "`>` לא כולל את 10 עצמו. `ok` לא מוזח, ולכן מודפס תמיד."),
        ("n = int(input())\nif n >= 18:\n    print(\"adult\")\nelse:\n    print(\"kid\")", [["18"]], "`>=` כולל את 18 עצמו."),
        ("a = int(input())\nif a > 0 and a < 10:\n    print(\"digit\")\nelse:\n    print(\"no\")", [["10"]], "`a < 10` לא מתקיים עבור 10, ולכן כל ה־`and` נכשל."),
        ("d = input()\nif d == \"sat\" or d == \"fri\":\n    print(\"weekend\")\nelse:\n    print(\"school\")", [["sun"]], "אף אחד משני התנאים לא מתקיים, ולכן רץ ה־`else`."),
        ("deg = int(input())\nif deg > 30:\n    print(\"hot\")\nelif deg > 20:\n    print(\"nice\")\nelse:\n    print(\"cold\")", [["30"], ["31"]], "בודקים לפי הסדר: הענף הראשון שמתקיים רץ, והשאר לא נבדקים."),
    ]
    for code, inputs, why in progs:
        for stdin in inputs:
            b.add(U, CO, "output", "המשתמש מקליד " + " ואחר כך ".join(f"`{x}`" for x in stdin) + ". מה יודפס?", H_C, why,
                  [{"kind": "stdout"}], code=code, stdin=stdin, answer=py(code, stdin))
    b.add(U, CO, "bug", "ציד באגים: הקוד לא רץ. באיזו שורה הבאג?", "בתנאי משווים עם `==`. סימן `=` אחד הוא השמה.",
          "בתנאי צריך `==`. `=` אחד שומר ערך במשתנה, ובתוך `if` זו שגיאה.",
          [{"kind": "bugline", "fix": "if n % 4 == 0:", "expect": "yes", "stdin": ["8"]}],
          lines=["n = int(input())", "if n % 4 = 0:", "    print(\"yes\")", "else:", "    print(\"no\")"], answer=1, stdin=["8"])
    lines = ["g = int(input())", "if g >= 55:", "    print(\"pass\")", "else:", "    print(\"fail\")"]
    shown = [lines[i] for i in (3, 0, 4, 1, 2)]
    b.add(U, CO, "parsons", "סדרו את השורות לתוכנית שמדפיסה pass לציון 55 ומעלה, ו־fail אחרת.", "קודם קולטים, אחר כך `if` ומה שבתוכו, ורק אז `else`.",
          "קלט ← תנאי ← הפקודה בתוך התנאי ← `else` ← הפקודה בתוך ה־`else`.",
          [{"kind": "parsons", "expect": "pass", "stdin": ["55"]}, {"kind": "parsons", "expect": "fail", "stdin": ["54"]}],
          lines=shown, answer=[shown.index(l) for l in lines])


# Code from the real exam (16.12 PDF). No review question may contain any of these: the exam stays fair.
EXAM_SNIPPETS = [
    'print("Start drawing")', "t.forward(50)\nt.left(90)\nt.left(90)\nt.right(90)", "t.left(90)\nt.left(90)\nt.right(90)",
    "t.forward(100)\nt.right(90)\nt.forward(50)\nt.right(90)\nt.forward(100)", "t.forward(80)\nt.right(120)\nt.forward(80)\nt.right(90)",
    't.color("blue")\nt.Forward(80)', "square_draw", "t.forward(150)", 'a = 5\nb = "5"', "def greet():", "23 // 4", "23 % 4",
    "x = 10\ny = x + 5\nx = 3", 'a = "3"\nb = 3', "total // 100", "next_year", "amout", "weeks", "temp", "rain",
    'num = int(input("Number: "))',
]


def check_exam_overlap(questions) -> None:
    for q in questions:
        texts = [q.get("code") or "", q.get("prompt", "")] + list(q.get("lines") or []) + ["\n".join(q.get("lines") or [])]
        texts += [str(v) for v in (q.get("option_code") or {}).values()] + [str(o) for o in q.get("options", [])]
        for snip in EXAM_SNIPPETS:
            if any(snip in t for t in texts):
                raise SystemExit(f"{q['id']} contains code from the real exam: {snip!r}")


def review(b) -> None:
    for build in (review_basics, review_func, review_input, review_cond, more_basics, more_func, more_input, more_cond):  # old ids stay stable
        build(b)
    check_exam_overlap([q for q in b.questions if q["unit"] == U])
