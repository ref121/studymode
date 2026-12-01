"""Grade 8 · SP01 (print, comments, def) and SP02 (Turtle)."""
from __future__ import annotations

import random

from common import DIRS, Bank, pos_text, py, py_error, tstate


def sp01(b: Bank):
    U = "SP01"
    # ---- output: order of lines, quotes, empty print, comments
    cases = [
        ('print("Hello")\nprint("World")', "כל `print` מדפיס שורה חדשה, לפי סדר השורות בקוד."),
        ('print("A")\nprint()\nprint("B")', "`print()` בלי כלום מדפיס שורה ריקה."),
        ('print("3 + 4")\nprint(3 + 4)', "בתוך מרכאות זה טקסט ומודפס כמו שהוא. בלי מרכאות Python מחשב: 7."),
        ('# print("one")\nprint("two")', "שורה שמתחילה ב־`#` היא הערה, ו־Python מדלג עליה."),
        ('print("Hi", "there")', "פסיק בין שני ערכים ב־`print` מדפיס אותם עם רווח אחד ביניהם."),
        ('print("x" * 3)', "`*` בין טקסט למספר חוזר על הטקסט 3 פעמים."),
        ('print(10 - 3)\nprint("10 - 3")', "בלי מרכאות מחושב 7, ועם מרכאות מודפס הטקסט כמו שהוא."),
        ('print("Go", "Go", "Go!")', "שלושה ערכים מופרדים בפסיקים: מודפסים בשורה אחת, עם רווח בין כל שניים."),
        ('print("Line 1")  # first\nprint("Line 2")', "מה שאחרי `#` בסוף שורה הוא הערה ולא מודפס."),
        ('def hello():\n    print("Hello")\n\nprint("Start")\nhello()\nhello()', "הגדרת פונקציה לא מריצה אותה. היא רצה רק בקריאה, וכאן קוראים לה פעמיים."),
        ('def a():\n    print("A")\n\ndef b():\n    print("B")\n\nb()\na()', "סדר ההדפסה נקבע לפי סדר הקריאות, לא לפי סדר ההגדרות."),
        ('def show():\n    print("*")\n    print("**")\n\nshow()\nprint("end")', "הקריאה ל־`show()` מדפיסה את שתי השורות שבתוך הפונקציה, ורק אחר כך `end`."),
        ('def greet():\n    print("Hi")\n\nprint("Bye")', "הפונקציה הוגדרה אבל אף אחד לא קרא לה, ולכן היא לא רצה."),
        ('def line():\n    print("-----")\n\nline()\nprint("Title")\nline()', "קוראים ל־`line()` לפני הכותרת ואחריה."),
    ]
    for code, why in cases:
        out = py(code)
        topic = "SP01.func" if "def " in code else "SP01.comments" if "#" in code else "SP01.order"
        b.add(U, topic, "output", "מה יודפס?", "קראו את הקוד שורה אחרי שורה, בדיוק לפי הסדר שבו Python מריץ אותו.",
              why, [{"kind": "stdout"}], code=code, answer=out)

    # ---- true / false about output
    tfs = [
        ('def hi():\n    print("hi")', "hi", "הקוד מדפיס hi.", False, "יש רק הגדרה של פונקציה, בלי קריאה אליה, ולכן לא מודפס כלום."),
        ('print("A")\n# print("B")\nprint("C")', "A\nC", "הקוד מדפיס שתי שורות: A ואחריה C.", True, "השורה האמצעית היא הערה."),
        ('print("5" + "5")', "10", "הקוד מדפיס 10.", False, "`\"5\"` הוא טקסט. חיבור של שני טקסטים מצמיד אותם: `55`."),
        ('print("ab", "cd")', "abcd", "הקוד מדפיס abcd.", False, "פסיק ב־`print` מוסיף רווח: `ab cd`."),
        ('print(2 * 3)', "6", "הקוד מדפיס 6.", True, "בלי מרכאות Python מחשב את הביטוי."),
        ('print("2 * 3")', "6", "הקוד מדפיס 6.", False, "עם מרכאות זה טקסט, ומודפס `2 * 3`."),
    ]
    for code, claim, stmt, val, why in tfs:
        b.add(U, "SP01.print", "tf", "נכון או לא נכון: " + stmt, "הריצו את הקוד בראש, שורה אחרי שורה.", why,
              [{"kind": "stdout_claim", "claim": claim}], code=code, options=["נכון", "לא נכון"],
              answer="נכון" if val else "לא נכון")

    # ---- bug hunting: tap the line
    bugs = [
        (['print("Hello")', 'print("World)', 'print("!")'], 1, 'print("World")', "SyntaxError", "חסרה מרכאה סוגרת אחרי World."),
        (['print("A")', 'Print("B")', 'print("C")'], 1, 'print("B")', "NameError", "`Print` עם P גדולה לא קיים. Python מבחין בין אותיות גדולות וקטנות."),
        (['print("Start")', 'print "Middle"', 'print("End")'], 1, 'print("Middle")', "SyntaxError", "ב־Python 3 חייבים סוגריים: `print(...)`."),
        (['def hello():', 'print("Hello")', 'hello()'], 1, '    print("Hello")', "IndentationError", "השורה שבתוך הפונקציה חייבת הזחה (רווחים בתחילת השורה)."),
        (['def hello():', '    print("Hello")', 'hello'], 2, 'hello()', None, "בלי סוגריים הפונקציה לא נקראת, ולכן לא מודפס כלום. צריך `hello()`."),
        (['print("one")', "print('two\")", 'print("three")'], 1, 'print("two")', "SyntaxError", "המרכאות לא תואמות: נפתח ב־' ונסגר ב־\"."),
        (['def stars()', '    print("***")', 'stars()'], 0, 'def stars():', "SyntaxError", "בסוף שורת `def` חייבות להיות נקודתיים `:`."),
    ]
    for lines, bad, fix, err, why in bugs:
        assert (py_error("\n".join(lines)) is not None) == (err is not None)
        b.add(U, "SP01.errors", "bug", "ציד באגים: התוכנית לא עובדת כמו שצריך. באיזו שורה הבאג?",
              "חפשו מרכאות, סוגריים, נקודתיים, הזחה ואותיות גדולות.", why,
              [{"kind": "bugline", "fix": fix, "expect": py("\n".join(lines[:bad] + [fix] + lines[bad + 1:]))}],
              lines=lines, answer=bad)

    # ---- order the lines to get the output
    orders = [
        (['print("Ready")', 'print("Set")', 'print("Go!")'], "Ready\nSet\nGo!"),
        (['def top():', '    print("+--+")', 'top()', 'print("|  |")', 'top()'], "+--+\n|  |\n+--+"),
        (['def a():', '    print("1")', 'def b():', '    print("2")', 'b()', 'a()'], "2\n1"),
    ]
    for lines, target in orders:
        rnd = random.Random(target)
        shown = lines[:]
        while shown == lines:
            rnd.shuffle(shown)
        answer = []
        used = set()
        for l in lines:
            i = next(i for i, x in enumerate(shown) if x == l and i not in used)
            used.add(i); answer.append(i)
        b.add(U, "SP01.order", "parsons", "סדרו את השורות כך שהפלט יהיה:\n`" + target.replace("\n", "` ↵ `") + "`",
              "מה צריך להופיע ראשון בפלט? איזו שורה מדפיסה אותו?", "הסדר בקוד קובע את סדר הפלט. פונקציה צריכה להיות מוגדרת לפני שקוראים לה.",
              [{"kind": "parsons", "expect": target}], lines=shown, answer=answer)

    # ---- fill
    b.add(U, "SP01.func", "fill", "השלימו כך שהפונקציה תרוץ ותדפיס Hi.", "איך מריצים פונקציה שהוגדרה?",
          "כדי להריץ פונקציה כותבים את השם שלה עם סוגריים: `say()`.",
          [{"kind": "blanks", "expect": "Hi"}], code='def say():\n    print("Hi")\n\n[[0]]',
          blanks=[{"options": ["say()", "say", "def say()", "print(say)"], "answer": "say()"}],
          option_hints={"say": "בלי סוגריים זו רק ההפניה לפונקציה, היא לא רצה.", "def say()": "`def` מגדיר פונקציה, לא מריץ אותה."})
    b.add(U, "SP01.print", "fill", "השלימו כך שיודפס בדיוק: `I love Python`", "שימו לב לרווחים ולמרכאות.",
          "פסיק בין שני ערכים ב־`print` מוסיף רווח אחד ביניהם.",
          [{"kind": "blanks", "expect": "I love Python"}], code='print("I love"[[0]] "Python")',
          blanks=[{"options": [",", "+", " ", ";"], "answer": ","}],
          option_hints={"+": "`+` מצמיד בלי רווח: `I lovePython`."})


# ---------------------------------------------------------------- SP02 ----
def turtle_path(rnd: random.Random, steps: int) -> list[str]:
    lines = []
    for _ in range(steps):
        kind = rnd.choice(["fd", "turn", "turn"])
        if kind == "fd":
            lines.append(f"t.forward({rnd.choice([30, 40, 50, 60, 80, 100])})")
        else:
            lines.append(f"t.{rnd.choice(['left', 'right'])}({rnd.choice([90, 90, 180])})")
    return lines


def sp02(b: Bank):
    U = "SP02"
    rnd = random.Random(2)
    # ---- where does the turtle face?
    made = 0
    while made < 12:
        lines = turtle_path(rnd, rnd.choice([4, 5, 6]))
        code = "\n".join(lines)
        h = round(tstate(code)["heading"]) % 360
        if h not in DIRS or sum(1 for l in lines if "left" in l or "right" in l) < 2:
            continue
        made += 1
        steps = []
        cur = 0
        for l in lines:
            if "left" in l or "right" in l:
                a = int(l.split("(")[1].rstrip(")"))
                cur = (cur + (a if "left" in l else -a)) % 360
                steps.append(f"{DIRS[cur]}")
        b.add(U, "SP02.state", "state", "הצב מתחיל באמצע המסך ופונה ימינה. לאן הוא פונה בסוף?",
              "עקבו רק אחרי הפניות. `left` מסובב נגד כיוון השעון, ו־`right` עם כיוון השעון.",
              "אחרי כל פנייה הצב פונה: " + " ← ".join(steps) + ". `forward` לא משנה כיוון.",
              [{"kind": "turtle_option", "field": "heading", "option_values": {"ימינה": 0, "למעלה": 90, "שמאלה": 180, "למטה": 270}}],
              code=code, options=["למעלה", "ימינה", "למטה", "שמאלה"], answer=DIRS[h], drawing="after")

    # ---- where is the turtle?
    made = 0
    while made < 10:
        lines = turtle_path(rnd, rnd.choice([3, 4, 5]))
        code = "\n".join(lines)
        st = tstate(code)
        x, y = round(st["x"]), round(st["y"])
        if (x, y) == (0, 0) or sum("forward" in l for l in lines) < 2:
            continue
        cands = {(x, y), (y, x), (-x, y), (x, -y), (-x, -y), (x + 50, y)}
        cands = [c for c in dict.fromkeys(cands) if c != (x, y)]
        rnd.shuffle(cands)
        opts = [(x, y)] + cands[:3]
        texts = [pos_text(*o) for o in opts]
        if len(set(texts)) < 4:
            continue
        made += 1
        rnd.shuffle(texts)
        b.add(U, "SP02.state", "state", "הצב מתחיל בנקודה (0, 0) ופונה ימינה. באיזו נקודה הוא נמצא בסוף? (x, y)",
              "ימינה מגדיל את x, למעלה מגדיל את y. עקבו אחרי הכיוון לפני כל `forward`.",
              f"הצב מסיים ב־`{pos_text(x, y)}`. x הוא המרחק ימינה (שלילי: שמאלה), ו־y המרחק למעלה (שלילי: למטה).",
              [{"kind": "turtle_option", "field": "pos", "option_values": {pos_text(*o): list(o) for o in opts}}],
              code=code, options=texts, answer=pos_text(x, y), drawing="after", code_options=True)

    # ---- pen up or down at the end?
    for lines in (["t.penup()", "t.forward(50)", "t.pendown()", "t.forward(30)", "t.penup()"],
                  ["t.pendown()", "t.forward(40)", "t.penup()", "t.left(90)", "t.pendown()", "t.forward(20)"],
                  ["t.forward(60)", "t.penup()", "t.right(90)", "t.forward(30)"]):
        code = "\n".join(lines)
        pen = tstate(code)["pen"]
        b.add(U, "SP02.pen", "state", "בסוף הקוד, העט של הצב מורם או מורד?", "מה הפקודה האחרונה ששינתה את העט?",
              "קובעת הפקודה האחרונה של העט: `penup` מרים, `pendown` מוריד. תנועה ופנייה לא משנות את העט.",
              [{"kind": "turtle_option", "field": "pen", "option_values": {"מורם": "up", "מורד": "down"}}],
              code=code, options=["מורם", "מורד"], answer="מורם" if pen == "up" else "מורד")

    # ---- what will the code draw?
    shapes = [
        ("ריבוע", ["t.forward(80)", "t.left(90)"] * 4, [("t.left(90)", "t.right(90)"), ("t.forward(80)", "t.forward(50)")], 3),
        ("משולש", ["t.forward(90)", "t.left(120)"] * 3, [("t.left(120)", "t.left(90)"), ("t.left(120)", "t.right(120)")], 2),
        ("מלבן", ["t.forward(100)", "t.left(90)", "t.forward(50)", "t.left(90)"] * 2, [("t.left(90)", "t.right(90)")], 2),
        ("מדרגות", ["t.forward(40)", "t.left(90)", "t.forward(40)", "t.right(90)"] * 2, [("t.left(90)", "t.right(90)")], 2),
        ("קו מקווקו", ["t.forward(30)", "t.penup()", "t.forward(20)", "t.pendown()"] * 2 + ["t.forward(30)"], [("t.penup()", "t.pendown()")], 2),
        ("אות L", ["t.left(90)", "t.forward(80)", "t.backward(80)", "t.right(90)", "t.forward(50)"], [("t.backward(80)", "t.forward(80)")], 1),
    ]
    for name, lines, swaps, extra in shapes:
        code = "\n".join(lines)
        variants = {"code": code}
        for old, new in swaps:
            variants[f"swap {old}"] = code.replace(old, new, 1 if old.startswith("t.forward") else -1)
            variants[f"swap all {old}"] = code.replace(old, new)
        variants["mirror"] = code.replace("left", "TMP").replace("right", "left").replace("TMP", "right")
        variants["short"] = "\n".join(lines[:-2]) if len(lines) > 3 else code + "\nt.forward(40)"
        sigs = {}
        for k, v in variants.items():
            sig = str(tstate(v)["drawing"])
            sigs.setdefault(sig, k)
        keys = list(sigs.values())
        if "code" not in keys or len(keys) < 3:
            continue
        others = [k for k in keys if k != "code"][:3]
        labels = ["ציור א", "ציור ב", "ציור ג", "ציור ד"][:1 + len(others)]
        option_code = {labels[0]: code}
        for lab, k in zip(labels[1:], others):
            option_code[lab] = variants[k]
        b.add(U, "SP02.geometry", "draw", "מה הקוד יצייר? בחרו את הציור הנכון. הנקודה האפורה היא המקום שבו הצב מתחיל.",
              "הצב מתחיל ופונה ימינה. ציירו לעצמכם את שתי הפקודות הראשונות, ובדקו באיזה ציור הן מופיעות.",
              f"הקוד מצייר {name}. שימו לב לכיוון הפניות (`left` נגד כיוון השעון) ולמקומות שבהם העט מורם.",
              [{"kind": "draw"}], code=code, options=labels, answer=labels[0], option_code=option_code)

    # ---- polygon angle bugs (fix the angle)
    for n, side in ((3, 90), (4, 70), (5, 60), (6, 50)):
        right = 360 // n
        wrongs = sorted({180 - right, 90 if n != 4 else 60, right + 30} - {right})[:3]
        code = "\n".join(f"t.forward({side})\nt.left({wrongs[0]})" for _ in range(n))
        opts = [f"להחליף את {wrongs[0]} ב־{a}" for a in [right] + wrongs[1:3]] + [f"להוסיף עוד `t.forward({side})`"]
        variants = {opts[0]: code.replace(f"left({wrongs[0]})", f"left({right})")}
        for o, a in zip(opts[1:-1], wrongs[1:3]):
            variants[o] = code.replace(f"left({wrongs[0]})", f"left({a})")
        variants[opts[-1]] = code + f"\nt.forward({side})"
        names = {3: "משולש שווה־צלעות", 4: "ריבוע", 5: "מחומש משוכלל", 6: "משושה משוכלל"}
        if wrongs[0] == right:
            continue
        b.add(U, "SP02.geometry", "bug", f"ציד באגים: הקוד אמור לצייר {names[n]}, אבל הציור יוצא לא נכון. מה התיקון?",
              f"בצורה משוכללת הצב מסתובב בסך הכול 360°, מחולק ל־{n} פניות.",
              f"כל פנייה צריכה להיות 360 ÷ {n} = {right} מעלות. זו הזווית החיצונית, לא הזווית שבתוך הצורה.",
              [{"kind": "options", "turtle": {"closed": True, "segments": n, "drawing": tstate(variants[opts[0]])["drawing"]}, "variants": variants}],
              code=code, options=opts, answer=opts[0], drawing="before")

    # ---- fill: pen and angles
    fills = [
        ("t.forward(40)\nt.[[0]]()\nt.forward(20)\nt.pendown()\nt.forward(40)", ["penup", "pendown", "hideturtle", "stamp"], "penup",
         {"segments": 2, "x": 100}, "SP02.pen", "רוצים שני קווים עם רווח ביניהם. מה חסר?", "`penup` מרים את העט לפני הרווח."),
        ("t.penup()\nt.forward(50)\nt.[[0]]()\nt.forward(50)", ["pendown", "penup", "showturtle", "home"], "pendown",
         {"segments": 1, "x": 100}, "SP02.pen", "רוצים שהצב יזוז 50 בלי לצייר, ואז יצייר קו של 50. מה חסר?", "העט מורם בהתחלה. כדי לצייר את הקו השני צריך להוריד אותו: `pendown`."),
        ("t.forward(60)\nt.left([[0]])\nt.forward(60)\nt.left([[0]])\nt.forward(60)\nt.left([[0]])", ["120", "60", "90", "180"], "120",
         {"closed": True, "segments": 3}, "SP02.geometry", "השלימו את הזווית כך שיצויר משולש שווה־צלעות סגור.", "360 ÷ 3 = 120."),
        ("t.forward(50)\nt.[[0]](90)\nt.forward(50)", ["left", "right", "forward", "backward"], "left",
         {"x": 50, "y": 50}, "SP02.state", "רוצים שהצב יסיים בנקודה (50, 50): ימינה ואז למעלה. מה חסר?", "כדי לעלות למעלה מכיוון ימינה פונים שמאלה: `left(90)`."),
        ("t.color([[0]])\nt.forward(70)", ['"red"', "red", "'red", "(red)"], '"red"',
         {"color": "red", "segments": 1}, "SP02.object", "השלימו כך שהקו יהיה אדום.", "שם הצבע הוא טקסט, ולכן כותבים אותו בין מרכאות: `\"red\"`."),
    ]
    for code, options, ans, goal, topic, prompt, why in fills:
        b.add(U, topic, "fill", prompt, "נסו כל אפשרות בראש: מה הצב יעשה איתה?", why,
              [{"kind": "blanks", "turtle": goal}], code=code, blanks=[{"options": options, "answer": ans}], drawing="target")

    # ---- object, method, parameter
    for line in ['t.forward(80)', 't.right(45)', 't.color("blue")', 't.pensize(5)', 't.shape("turtle")', 'bob.left(30)']:
        obj, rest = line.split(".", 1)
        meth, param = rest.split("(", 1)
        param = param.rstrip(")")
        opts = [obj, meth, param, f"{obj}.{meth}"]
        b.add(U, "SP02.object", "opm", "בשורת הקוד הזו, מה האובייקט, מה הפעולה ומה הפרמטר?",
              "האובייקט כתוב לפני הנקודה, הפעולה אחריה, והפרמטר בתוך הסוגריים.",
              f"`{obj}` הוא האובייקט (הצב), `{meth}` היא הפעולה, ו־`{param}` הוא הפרמטר שהפעולה מקבלת." +
              (" גם צב בשם `bob` הוא אובייקט: השם לא משנה." if obj == "bob" else ""),
              [{"kind": "ast_call"}], code=line,
              slots=[{"key": "object", "label": "האובייקט"}, {"key": "method", "label": "הפעולה"}, {"key": "parameter", "label": "הפרמטר"}],
              options=opts, answer={"object": obj, "method": meth, "parameter": param})

    # ---- pseudo-code to code (ordering, one decoy line)
    pseudos = [
        (["עט מורם", "קדימה 50", "עט מורד", "קדימה 50"], ["t.penup()", "t.forward(50)", "t.pendown()", "t.forward(50)"], "t.left(90)"),
        (["צבע כחול", "קדימה 60", "ימינה 90", "קדימה 60"], ['t.color("blue")', "t.forward(60)", "t.right(90)", "t.forward(60)"], "t.left(90)"),
        (["קדימה 80", "שמאלה 120", "קדימה 80", "שמאלה 120", "קדימה 80"], ["t.forward(80)", "t.left(120)", "t.forward(80)", "t.left(120)", "t.forward(80)"], "t.left(90)"),
        (["עובי עט 4", "אחורה 40", "שמאלה 90", "קדימה 40"], ["t.pensize(4)", "t.backward(40)", "t.left(90)", "t.forward(40)"], "t.right(90)"),
        (["קדימה 30", "חותמת", "קדימה 30", "חותמת", "הסתר צב"], ["t.forward(30)", "t.stamp()", "t.forward(30)", "t.stamp()", "t.hideturtle()"], "t.showturtle()"),
    ]
    for i, (pseudo, lines, decoy) in enumerate(pseudos):
        rnd2 = random.Random(i)
        pool = list(dict.fromkeys(lines)) + [decoy]
        shown = pool[:]
        rnd2.shuffle(shown)
        answer = [shown.index(l) for l in lines]
        st = tstate("\n".join(lines))
        goal = {k: st[k] for k in ("x", "y", "heading", "color", "pensize", "segments", "stamps", "visible")}
        b.add(U, "SP02.pseudo", "pseudo", "סדרו את שורות הקוד לפי הפסאודו־קוד. שורה אחת מיותרת. שורה יכולה לחזור יותר מפעם אחת.",
              "תרגמו כל שורה של הפסאודו־קוד לפקודה אחת, לפי הסדר.",
              "כל שורה בפסאודו־קוד היא פקודה אחת. השורה " + f"`{decoy}`" + " לא מופיעה בפסאודו־קוד.",
              [{"kind": "parsons", "turtle": goal}], pseudo=pseudo, lines=shown, answer=answer, drawing="after")

    # ---- pseudo-code to code (choose)
    choose = [
        ("עט מורם, קדימה 40, עט מורד", "t.penup()\nt.forward(40)\nt.pendown()",
         ["t.pendown()\nt.forward(40)\nt.penup()", "t.forward(40)\nt.penup()\nt.pendown()", "t.penup()\nt.pendown()\nt.forward(40)"]),
        ("שמאלה 90, קדימה 50", "t.left(90)\nt.forward(50)",
         ["t.right(90)\nt.forward(50)", "t.forward(50)\nt.left(90)", "t.left(50)\nt.forward(90)"]),
    ]
    for pseudo, right, wrongs in choose:
        opts = [right] + wrongs
        st = tstate(right)
        goal = {k: st[k] for k in ("x", "y", "heading", "pen", "segments")}
        b.add(U, "SP02.pseudo", "pseudo", f"איזה קוד מתאים לפסאודו־קוד: {pseudo}?", "בדקו גם את הסדר וגם את הכיוון.",
              "רק בקוד הנכון הפקודות מופיעות באותו סדר ובאותו כיוון כמו בפסאודו־קוד.",
              [{"kind": "options", "turtle": goal, "variants": {o: o for o in opts}}],
              options=opts, answer=right, code_options=True)

    # ---- true/false about turtle
    tts = [
        ("t.left(90)\nt.right(90)", "heading", 0, "בסוף הצב פונה ימינה, כמו בהתחלה."),
        ("t.forward(50)\nt.backward(50)", "closed", True, "הצב חוזר לנקודת ההתחלה."),
        ("t.right(90)\nt.forward(40)", "bbox_below", True, "הקו שצויר נמצא מתחת לנקודת ההתחלה."),
        ("t.penup()\nt.forward(100)", "segments", 1, "הקוד מצייר קו אחד."),
        ("t.left(180)\nt.forward(30)", "x", -30, "הצב מסיים משמאל לנקודת ההתחלה, ב־x = −30."),
    ]
    for code, field, value, stmt in tts:
        st = tstate(code)
        claim = {"below": True} if field == "bbox_below" else {field: value}
        truth = (st["bbox"] is not None and st["bbox"][3] <= 1e-9) if field == "bbox_below" else \
            (abs(st[field] - value) < 1e-6 if isinstance(value, (int, float)) and not isinstance(value, bool) else st[field] == value)
        b.add(U, "SP02.state", "tf", "נכון או לא נכון: " + stmt, "דמיינו את הצב: התחלה ב־(0, 0), פונה ימינה.",
              ("נכון. " if truth else "לא נכון. ") + "עקבו אחרי הפקודות: " + " ← ".join(f"`{l}`" for l in code.split("\n")) + ".",
              [{"kind": "turtle_claim", "claim": claim}],
              code=code, options=["נכון", "לא נכון"], answer="נכון" if truth else "לא נכון", drawing="after")
