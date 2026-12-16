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
          answer=[shown.index(l) for l in lines], drawing="after")
    lines = ["def dash():", "    t.forward(20)", "    t.penup()", "    t.forward(10)", "    t.pendown()", "dash()"]
    shown = [lines[i] for i in (3, 0, 5, 2, 1, 4)]
    b.add(U, FN, "parsons", "סדרו את השורות: פונקציה שמציירת קו קצר ומשאירה אחריו רווח, וקריאה אליה.",
          "בתוך הפונקציה: קו, הרמת עט, רווח, הורדת עט. הקריאה באה אחרי ההגדרה.",
          "`dash()` מציירת 20 צעדים, מרימה את העט, עוברת 10 צעדים בלי לצייר ומורידה את העט שוב.",
          [{"kind": "parsons", "turtle": {"x": 30, "segments": 1, "pen": "down"}}], lines=shown,
          answer=[shown.index(l) for l in lines], drawing="after")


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


def review(b) -> None:
    for build in (review_basics, review_func, review_input, review_cond):
        build(b)
