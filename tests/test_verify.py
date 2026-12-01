"""The checks must reject wrong answers, not only accept right ones.

For every sample question we swap the answer for each wrong option (or a wrong
value) and expect the verifier to fail. Also checks the turtle simulator and
the curriculum rules on known cases.
"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import turtle_sim  # noqa: E402
import verify  # noqa: E402
from curriculum import lint_question  # noqa: E402

CLASS = json.loads((ROOT / "content" / "grade8-python.json").read_text(encoding="utf-8"))


def passes(q, lang="python"):
    R = verify.Runner(lang)
    rounds = [True, False] if R.collecting else [False]
    try:
        for collect in rounds:
            if not collect:
                R.finish_collecting()
            for entry in q["verify"]:
                try:
                    verify.check_entry(R, q, entry)
                except verify.Fail:
                    if not collect:
                        raise
        return True
    except verify.Fail:
        return False


class WrongAnswersFail(unittest.TestCase):
    def test_every_sample_passes(self):
        for q in CLASS["questions"]:
            with self.subTest(q=q["id"]):
                self.assertTrue(passes(q))

    def test_each_wrong_option_fails(self):
        for q in CLASS["questions"]:
            if isinstance(q.get("answer"), str) and q.get("options"):
                for opt in q["options"]:
                    if opt == q["answer"]:
                        continue
                    bad = copy.deepcopy(q)
                    bad["answer"] = opt
                    with self.subTest(q=q["id"], option=opt):
                        self.assertFalse(passes(bad))

    def test_each_wrong_blank_fails(self):
        for q in CLASS["questions"]:
            for i, b in enumerate(q.get("blanks", [])):
                for opt in b["options"]:
                    if opt == b["answer"]:
                        continue
                    bad = copy.deepcopy(q)
                    bad["blanks"][i]["answer"] = opt
                    with self.subTest(q=q["id"], blank=i, option=opt):
                        self.assertFalse(passes(bad))

    def test_wrong_free_answers_fail(self):
        by_id = {q["id"]: q for q in CLASS["questions"]}
        bad = copy.deepcopy(by_id["SP03-001"]); bad["answer"] = "10"
        self.assertFalse(passes(bad))
        bad = copy.deepcopy(by_id["SP03-002"]); bad["answer"]["4:b"] = "4"
        self.assertFalse(passes(bad))
        bad = copy.deepcopy(by_id["SP02-004"]); bad["answer"]["object"] = "left"
        self.assertFalse(passes(bad))
        bad = copy.deepcopy(by_id["SP02-005"]); bad["answer"] = [2, 0, 1, 3]  # right instead of left
        self.assertFalse(passes(bad))


class TurtleSim(unittest.TestCase):
    def test_square_closes_facing_right(self):
        t, _ = turtle_sim.run("for i in range(4):\n    t.forward(50)\n    t.right(90)")
        s = t.state()
        self.assertTrue(s["closed"]); self.assertEqual(s["heading"], 0); self.assertEqual(s["segments"], 4)
        self.assertEqual(s["bbox"], [0, -50, 50, 0])  # right turns go below the start line

    def test_pen_and_colour(self):
        t, _ = turtle_sim.run('import turtle\nt = turtle.Turtle()\nt.color("red")\nt.penup()\nt.fd(10)\nt.pd()\nt.fd(5)')
        s = t.state()
        self.assertEqual((s["x"], s["segments"], s["color"], s["pen"]), (15, 1, "red", "down"))


class Curriculum(unittest.TestCase):
    def q(self, unit, code, **extra):
        return dict({"unit": unit, "code": code, "verify": []}, **extra)

    def test_break_never(self):
        self.assertTrue(lint_question(self.q("SP05", "for i in range(3):\n    break"), "grade8-core"))

    def test_if_not_before_sp04(self):
        self.assertTrue(lint_question(self.q("SP03", "x = 1\nif x > 0:\n    print(x)"), "grade8-core"))
        self.assertFalse(lint_question(self.q("SP04", "x = 1\nif x > 0:\n    print(x)"), "grade8-core"))

    def test_enrichment(self):
        code = "import random\nx = random.randint(1, 6)\nprint(x)"
        self.assertTrue(lint_question(self.q("SP03", code), "grade8-core"))
        self.assertFalse(lint_question(self.q("SP03", code, enrichment=True), "grade8-core"))

    def test_while_and_params_are_enrichment(self):
        self.assertTrue(lint_question(self.q("SP05", "x = 0\nwhile x < 3:\n    x += 1"), "grade8-core"))
        self.assertTrue(lint_question(self.q("SP05", "def f(n):\n    print(n)\nf(2)"), "grade8-core"))


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(verify.csharp_runner.available(), "dotnet not installed")
class CSharpChecks(unittest.TestCase):
    """The C# checks run real dotnet and must reject wrong pictures and wrong blanks."""
    C10 = json.loads((ROOT / "content" / "grade10-csharp.json").read_text(encoding="utf-8"))

    def by_id(self, qid):
        return copy.deepcopy(next(q for q in self.C10["questions"] if q["id"] == qid))

    def test_memory_picture(self):
        q = self.by_id("C-mem-01")
        self.assertTrue(passes(q, "csharp"))
        q["memory"]["objects"][0]["cells"][0] = 1          # the change through b is visible through a
        self.assertFalse(passes(q, "csharp"))
        q = self.by_id("C-mem-02")
        q["memory"]["vars"][1]["ref"] = "A"                 # b is a new array, not a
        self.assertFalse(passes(q, "csharp"))

    def test_wrong_blanks(self):
        for qid in ("C-cond-01", "C-loop-01", "C-loop-11"):
            q = self.by_id(qid)
            self.assertTrue(passes(q, "csharp"))
            for i, b in enumerate(q["blanks"]):
                for opt in b["options"]:
                    if opt != b["answer"]:
                        bad = copy.deepcopy(q); bad["blanks"][i]["answer"] = opt
                        with self.subTest(q=qid, blank=i, option=opt):
                            self.assertFalse(passes(bad, "csharp"))

    def test_wrong_output(self):
        q = self.by_id("C-basic-04")
        q["answer"] = "6"                                     # 1 + 2 + "3" is "33"
        self.assertFalse(passes(q, "csharp"))
