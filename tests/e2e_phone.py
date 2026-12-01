#!/usr/bin/env python3
"""Phone-sized smoke test of the built site: answers every sample question,
tries the hint path and the wrong-twice path, and saves screenshots.

    python3 tools/verify.py && python3 tests/e2e_phone.py [out_dir]
Needs: playwright + a Chrome/Chromium binary.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "screens")
OUT.mkdir(parents=True, exist_ok=True)
DATA = json.loads((SITE / "content" / "grade8-python.json").read_text(encoding="utf-8"))
Q = {q["id"]: q for q in DATA["questions"]}
PORT = 8765


def answer(page, q, wrong=False):
    t = q["type"]
    if t in ("mcq", "tf", "bug", "fill", "state", "pseudo"):
        target = q["answer"].replace("`", "")
        idx = page.evaluate("""([t, wrong]) => {
            const bs=[...document.querySelectorAll('#ia .option:not([disabled])')];
            return bs.findIndex(b => wrong ? b.textContent.trim() !== t : b.textContent.trim() === t);}""", [target, wrong])
        assert idx >= 0, (q["id"], target)
        page.locator("#ia .option:not([disabled])").nth(idx).click()
    elif t == "output":
        page.fill("#out", "10" if wrong else q["answer"])
    elif t == "trace":
        for key, val in q["answer"].items():
            page.fill(f'input[data-k="{key}"]', "0" if wrong else val)
    elif t == "parsons":
        order = list(reversed(q["answer"])) if wrong else q["answer"]
        for i in order:
            page.locator("#pool button", has_text=q["lines"][i]).first.click()
    elif t == "opm":
        for s in q["slots"]:
            v = q["options"][0] if wrong and s["key"] != "object" else q["answer"][s["key"]]
            page.locator(f'[data-slot="{s["key"]}"] button[data-v="{v}"]').click()
    page.click("#check")


def main():
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "-d", str(SITE)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    errors = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
            ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3,
                                is_mobile=True, has_touch=True, locale="he-IL")
            page = ctx.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)

            # 1. join with the class code; SP03 is locked until SP02 reaches 85%
            page.goto(f"http://localhost:{PORT}/")
            page.fill("#code", "py8-demo")
            page.click("#go")
            page.wait_for_selector("text=SP02 · מציירים עם Turtle")
            assert page.locator("text=ייפתח אחרי 85% שליטה ב־SP02").count() == 1
            page.screenshot(path=str(OUT / "01-home.png"))

            # 2. teacher preview opens every unit; walk through each topic
            page.goto(f"http://localhost:{PORT}/?preview")
            page.wait_for_selector("[data-topic]")
            shots = {"SP02-002": "03-bug-turtle", "SP03-002": "05-trace", "SP02-005": "04-parsons"}
            for topic in [t["id"] for u in DATA["units"] for t in u["topics"]]:
                page.goto(f"http://localhost:{PORT}/?preview")
                page.click(f'[data-topic="{topic}"]')
                while page.locator("article[data-qid]").count():
                    qid = page.get_attribute("article[data-qid]", "data-qid")
                    q = Q[qid]
                    if qid == "SP03-001":           # hint path: wrong, then right
                        answer(page, q, wrong=True)
                        page.wait_for_selector(".feedback.hint")
                        assert "טקסט" in page.inner_text(".feedback.hint")
                        page.screenshot(path=str(OUT / "02-hint.png"))
                        page.fill("#out", q["answer"]); page.click("#check")
                        page.wait_for_selector(".feedback.ok")
                    elif qid == "SP02-002":         # wrong twice: explanation + right option marked
                        page.screenshot(path=str(OUT / f"{shots[qid]}.png"))
                        answer(page, q, wrong=True); page.wait_for_selector(".feedback.hint")
                        answer(page, q, wrong=True); page.wait_for_selector(".feedback.bad")
                        assert page.locator(".option.right").count() == 1
                    else:
                        if qid in shots:
                            answer_page_shot = True
                        answer(page, q)
                        page.wait_for_selector(".feedback.ok", timeout=3000)
                        if qid in shots:
                            page.screenshot(path=str(OUT / f"{shots[qid]}.png"), full_page=True)
                    page.click("#check")             # next question
                page.wait_for_selector("text=חזרה לדף הבית")

            # 3. the mistake now waits in "my mistakes" for tomorrow's review
            page.goto(f"http://localhost:{PORT}/?preview")
            assert "2 לחזרה היום" in page.inner_text("#mist"), page.inner_text("#mist")
            page.screenshot(path=str(OUT / "06-home-after.png"))
            page.click("#mist")
            while page.locator("article[data-qid]").count():
                answer(page, Q[page.get_attribute("article[data-qid]", "data-qid")])
                page.wait_for_selector(".feedback.ok")
                page.click("#check")
            page.click("text=חזרה לדף הבית")
            assert "אין חזרות להיום" in page.inner_text("#mist"), page.inner_text("#mist")

            # 4. mock exam without a timer by default (grade 8)
            page.click("#exam")
            assert not page.is_checked("#timer")
            page.click("#start")
            while page.locator("article[data-qid]").count():
                answer(page, Q[page.get_attribute("article[data-qid]", "data-qid")])
            page.wait_for_selector("text=ציון:")
            assert page.locator(".feedback").count() == 0
            b.close()
    finally:
        server.terminate()
    if errors:
        print("console errors:", *errors, sep="\n  ")
        return 1
    print("e2e ok; screenshots in", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
