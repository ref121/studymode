#!/usr/bin/env python3
"""Phone-sized smoke test of the built site: answers every sample question,
tries the hint path and the wrong-twice path, and saves screenshots.

    python3 tools/verify.py && python3 tests/e2e_phone.py [out_dir]
Needs: playwright + a Chrome/Chromium binary.
"""
import json
import urllib.parse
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


WRONG = iter(range(10**6))


def answer(page, q, wrong=False):
    t = q["type"]
    bad = f"10{next(WRONG) % 2 or ''}"  # a different wrong text each time, so the input really changes
    if t == "bug" and q.get("lines"):
        others = page.locator(f'#ia .option:not([disabled]):not([data-i="{q["answer"]}"])')
        if wrong and others.count():
            others.first.click()
        else:
            page.locator(f'#ia .option[data-i="{q["answer"]}"]').click()
    elif t in ("pseudo", "parsons") and q.get("lines"):
        while page.locator("#slot button").count():  # after a wrong try the old order stays: clear it
            page.locator("#slot button").first.click()
        order = list(reversed(q["answer"])) if wrong else q["answer"]
        for i in order:
            page.locator("#pool button", has_text=q["lines"][i]).first.click()
    elif t in ("fill", "cond", "loop"):
        for i, b in enumerate(q["blanks"]):
            if wrong and i == 0:
                page.locator(f'[data-blank="0"] button:not([disabled])').filter(has_not_text=b["answer"]).first.click() \
                    if False else page.locator(f'[data-blank="0"] button:not([disabled]):not([data-v={json.dumps(b["answer"])}])').first.click()
            else:
                page.locator(f'[data-blank="{i}"] button[data-v={json.dumps(b["answer"])}]').click()
    elif t == "draw":
        sel = f'#ia .option:not([disabled]):not([data-o="{q["answer"]}"])' if wrong else f'#ia .option[data-o="{q["answer"]}"]'
        page.locator(sel).first.click()
    elif t in ("mcq", "tf", "state", "reverse", "bug", "pseudo"):
        target = q["answer"].replace("`", "")
        idx = page.evaluate("""([t, wrong]) => {
            const bs=[...document.querySelectorAll('#ia .option:not([disabled])')];
            return bs.findIndex(b => wrong ? b.textContent.trim() !== t : b.textContent.trim() === t);}""", [target, wrong])
        assert idx >= 0, (q["id"], target)
        page.locator("#ia .option:not([disabled])").nth(idx).click()
    elif t == "output":
        page.fill("#out", bad if wrong else q["answer"])
    elif t == "value":
        page.fill("#val", "z" + bad if wrong else q["answer"])
    elif t == "trace":
        for key, val in q["answer"].items():
            page.fill(f'input[data-k="{key}"]', bad if wrong else val)
    elif t == "opm":
        for s_ in q["slots"]:
            v = q["options"][0] if wrong and s_["key"] != "object" else q["answer"][s_["key"]]
            page.locator(f'[data-slot="{s_["key"]}"] button[data-v={json.dumps(v)}]').click()
    elif t == "memory":
        key = memory_key(q)
        for k in q["ask"]:
            el = page.locator(f'[data-k="{k}"]')
            v = key[k] if not wrong else "9999"
            if el.evaluate("e => e.tagName") == "SELECT":
                el.select_option(v if not wrong else "null" if key[k] != "null" else (q["memory"]["objects"] or [{"id": "null"}])[0]["id"])
            else:
                el.fill(v)
    if page.locator("#check[disabled]").count():
        raise AssertionError(f"check button still disabled: {q['id']} ({t}, wrong={wrong})")
    page.click("#check")


def esc(v):
    return v.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "&#39;")


def memory_key(q):
    m, key = q["memory"], {}
    for v in m.get("vars", []):
        key["var:" + v["name"]] = (v["ref"] or "null") if "ref" in v else str(v["value"])
    for o in m.get("objects", []):
        if o["kind"] == "array":
            for i, c in enumerate(o["cells"]):
                key[f'{o["id"]}[{i}]'] = (c["ref"] or "null") if isinstance(c, dict) else str(c)
        else:
            for n, v in o["fields"]:
                key[f'{o["id"]}.{n}'] = (v["ref"] or "null") if isinstance(v, dict) else str(v)
    return key


def teacher(page, base, class_id):
    page.goto(base)
    page.fill("#code", "sudo"); page.click("#go")
    page.wait_for_selector("text=מצב מורה")
    page.click(f'[data-cls="{class_id}"]')
    page.wait_for_selector("[data-topic]")


def walk(page, Q, shots, out):
    """Answer every question of the open practice session (correctly)."""
    n = 0
    while page.locator("article[data-qid]").count():
        qid = page.get_attribute("article[data-qid]", "data-qid")
        q = Q[qid]
        answer(page, q)
        page.wait_for_selector(".feedback.ok", timeout=4000)
        if qid in shots:
            page.screenshot(path=str(out / f"{shots[qid]}.png"), full_page=True)
        page.click("#check")
        n += 1
    return n


def main():
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "-d", str(SITE)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    errors = []
    base = f"http://localhost:{PORT}/"
    C10 = json.loads((SITE / "content" / "grade10-csharp.json").read_text(encoding="utf-8"))
    Q10 = {q["id"]: q for q in C10["questions"]}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
            ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3,
                                is_mobile=True, has_touch=True, locale="he-IL")
            page = ctx.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.route("https://docs.google.com/**", lambda route: route.fulfill(status=200, body="ok"))

            # 1. grade 8: join; SP02 onwards locked until 85% in SP01
            page.goto(base)
            page.fill("#code", "champ")
            page.click("#go")
            page.wait_for_selector("text=SP01 · פלט ופונקציה")
            # SP01-SP03 are open (where the class is now); SP04 waits for 85% in SP03
            assert page.locator("text=ייפתח אחרי 85% שליטה ב־SP03").count() == 1
            assert page.locator('[data-topic="SP03.divmod"]:not([disabled])').count() == 1
            assert page.locator('[data-topic="SP04.if"][disabled]').count() == 1
            page.screenshot(path=str(OUT / "01-home.png"))

            # anonymous counting: student events reach the form; nothing identifying; nothing from the teacher
            sent = []
            def grab(route):
                sent.append(route.request.post_data or "")
                route.fulfill(status=200, body="ok")
            page.route("https://docs.google.com/**", grab)
            index_path = SITE / "content" / "index.json"
            original_index = index_path.read_text(encoding="utf-8")
            try:
                idx = json.loads(original_index)
                idx["analytics"] = {"form": "https://docs.google.com/forms/d/e/TEST/formResponse", "entry": "entry.1"}
                index_path.write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")
                page.evaluate("localStorage.clear()")
                page.goto(base)
                page.fill("#code", "champ"); page.click("#go")
                page.wait_for_selector("[data-topic]")
                page.click('[data-topic="SP01.comments"]')
                walk(page, Q, {}, OUT)
                page.wait_for_timeout(300)
                events = [urllib.parse.parse_qs(b).get("entry.1", [""])[0] for b in sent]
                def has(prefix):
                    return any(e.startswith(prefix) for e in events)
                assert has("join|grade8-python|phone|browser|") and has("practice_start|grade8-python|phone|browser|SP01.comments") \
                    and has("round_done|grade8-python|phone|browser|SP01.comments:") and has("answer|grade8-python|phone|browser|SP01-"), events
                # a wrong pick is reported only as one of the offered options; typed text is never sent
                sent.clear()
                page.goto(base); page.click('[data-topic="SP03.input"]')
                for _ in range(6):
                    qid = page.get_attribute("article[data-qid]", "data-qid")
                    answer(page, Q[qid], wrong=True); page.wait_for_selector(".feedback")
                    if page.locator(".feedback.hint").count():
                        answer(page, Q[qid], wrong=True); page.wait_for_selector(".feedback.bad, .feedback.ok")
                    page.click("#check")
                    if not page.locator("article[data-qid]").count():
                        break
                page.wait_for_timeout(300)
                lines = [urllib.parse.parse_qs(b).get("entry.1", [""])[0] for b in sent]
                answers = [l for l in lines if l.startswith("answer|")]
                assert answers, lines
                for l in answers:
                    parts = l.split("|")[4].split(":")
                    q = Q[parts[0]]
                    if len(parts) > 2:
                        pick = ":".join(parts[2:])
                        offered = set(q.get("options", [])) | {o for b in q.get("blanks", []) for o in b["options"]}
                        assert pick in offered or pick.startswith("line ") or " / " in pick, (l, "typed text leaked")
                    assert "z10" not in l and "|10" not in l, l
                page.goto(base); page.wait_for_selector("[data-topic]"); page.wait_for_timeout(300)
                assert any(e.startswith("open|") for e in [urllib.parse.parse_qs(b).get("entry.1", [""])[0] for b in sent])
                sent.clear()
                page.evaluate("localStorage.clear()")
                teacher(page, base, "grade8-python")
                page.click('[data-topic="SP01.comments"]'); walk(page, Q, {}, OUT); page.wait_for_timeout(300)
                assert not sent, sent
                # after leaving teacher mode, the same device still is not counted, even with a class code
                page.goto(base); page.click("#switch"); page.click("#leave")
                page.fill("#code", "champ"); page.click("#go"); page.wait_for_selector("[data-topic]")
                page.click('[data-topic="SP01.comments"]'); walk(page, Q, {}, OUT); page.wait_for_timeout(300)
                assert not sent, sent
            finally:
                index_path.write_text(original_index, encoding="utf-8")
                page.unroute("https://docs.google.com/**")
                # the real form is configured in the site: never send test traffic to it
                page.route("https://docs.google.com/**", lambda route: route.fulfill(status=200, body="ok"))
            page.evaluate("localStorage.clear()")
            page.goto(base)
            page.fill("#code", "champ"); page.click("#go")
            page.wait_for_selector("[data-topic]")

            # ?preview: all units open on this visit, without changing the saved class
            page.goto(base + "?preview")
            page.wait_for_selector('[data-topic="SP05.for"]:not([disabled])')
            page.goto(base)
            page.wait_for_selector('[data-topic="SP04.if"][disabled]')

            # teacher mode: wrong teacher code is rejected; SUDO opens the class picker
            page.evaluate("localStorage.clear()")
            page.goto(base)
            page.fill("#code", "sudoo"); page.click("#go")
            page.wait_for_selector("text=לא מצאנו כיתה")
            teacher(page, base, "grade8-python")
            assert page.locator('[data-topic="SP05.for"]:not([disabled])').count() == 1

            # scoring: one round of correct first-try answers masters a topic (3 stars)
            page.click('[data-topic="SP01.print"]')
            walk(page, Q, {}, OUT)
            page.click("text=חזרה לדף הבית")
            assert page.locator('[data-topic="SP01.print"] .stars .off').inner_text() == "", "topic not mastered after a perfect round"

            # 2. hint path and wrong-twice path
            page.goto(base)
            page.click('[data-topic="SP03.input"]')
            seen = 0
            while page.locator("article[data-qid]").count():
                qid = page.get_attribute("article[data-qid]", "data-qid")
                if qid == "SP03-001":
                    answer(page, Q[qid], wrong=True)
                    page.wait_for_selector(".feedback.hint")
                    assert "טקסט" in page.inner_text(".feedback.hint")
                    page.screenshot(path=str(OUT / "02-hint.png"))
                    page.fill("#out", Q[qid]["answer"]); page.click("#check")
                    page.wait_for_selector(".feedback.ok")
                else:
                    answer(page, Q[qid], wrong=True); page.wait_for_selector(".feedback.hint")
                    answer(page, Q[qid], wrong=True); page.wait_for_selector(".feedback.bad, .feedback.ok")
                page.click("#check"); seen += 1

            # 3. every grade 8 topic, every question, answered correctly
            shots = {"SP02-002": "03-bug-turtle", "SP03-002": "05-trace", "SP02-005": "04-pseudo"}
            for qid, q in Q.items():
                if q["type"] == "draw" and "draw" not in shots.values():
                    shots[qid] = "06-draw"
            answered = 0
            for topic in [t["id"] for u in DATA["units"] for t in u["topics"]]:
                page.goto(base)
                page.click(f'[data-topic="{topic}"]')
                answered += walk(page, Q, shots, OUT)
                page.wait_for_selector("text=חזרה לדף הבית")
            assert answered >= 50, answered

            # 4. mistakes come back for review today; mock exam has no timer by default and no feedback
            page.goto(base)
            assert "לחזרה היום" in page.inner_text("#mist"), page.inner_text("#mist")
            page.click("#exam")
            assert not page.is_checked("#timer")
            page.click("#start")
            while page.locator("article[data-qid]").count():
                answer(page, Q[page.get_attribute("article[data-qid]", "data-qid")])
            page.wait_for_selector("text=ציון:")

            # 5. grade 10 as a student: P01-P08 open, P09 waits; then as the teacher for the new C# types
            page.evaluate("localStorage.clear()")
            page.goto(base)
            page.fill("#code", "ort-rimon"); page.click("#go")
            page.wait_for_selector("text=P07 · מערכים")
            assert page.locator('[data-topic="P08.strings"]:not([disabled])').count() == 1
            assert page.locator("text=ייפתח אחרי 85% שליטה ב־P08").count() == 1
            page.evaluate("localStorage.clear()")
            teacher(page, base, "grade10-csharp")
            page.goto(base)
            page.click("#exam")
            assert page.is_checked("#timer")
            shots10 = {"C-mem-06": "07-memory-object", "C-mem-10": "08-memory-array", "C-cond-05": "09-cond", "C-loop-12": "10-loop"}
            for topic in ("P13.memory", "P07.memory", "P03.cond", "P06.loopfill", "P02.cond", "P07.arrays", "P09.memory"):
                page.goto(base)
                page.click(f'[data-topic="{topic}"]')
                walk(page, Q10, shots10, OUT)
            page.goto(base)
            page.screenshot(path=str(OUT / "11-home-grade10.png"), full_page=True)

            # 6. the teacher changes the class code: same code -> straight in; new code -> asked once, progress kept
            page.evaluate("localStorage.clear()")
            page.goto(base)
            page.fill("#code", "ort rimon"); page.click("#go")
            page.wait_for_selector("[data-topic]")
            page.click('[data-topic="P07.memory"]')
            answer(page, Q10[page.get_attribute("article[data-qid]", "data-qid")])
            page.wait_for_selector(".feedback")
            page.goto(base)
            page.wait_for_selector("[data-topic]")
            stars_before = page.inner_text("#app")
            index_path = SITE / "content" / "index.json"
            original = index_path.read_text(encoding="utf-8")
            try:
                idx = json.loads(original)
                for c in idx["classes"]:
                    if c["id"] == "grade10-csharp":
                        c["code"] = "NEW CODE"
                index_path.write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")
                page.goto(base)
                page.wait_for_selector("text=קוד הכיתה התחלף")
                page.fill("#code", "ort rimon"); page.click("#go")
                page.wait_for_selector("text=לא מצאנו כיתה")
                page.fill("#code", "new code"); page.click("#go")
                page.wait_for_selector("[data-topic]")
                assert page.inner_text("#app") == stars_before, "progress was lost"
            finally:
                index_path.write_text(original, encoding="utf-8")

            # 7. a topic that is fully mastered suggests the next topic instead of repeating the same questions
            page.evaluate("localStorage.clear()")
            page.goto(base)
            page.fill("#code", "champ"); page.click("#go")
            page.wait_for_selector("[data-topic]")
            done = {q["id"]: {"box": 1, "seen": 1, "wrong": 0, "due": 0, "streak": 1}
                    for q in DATA["questions"] if q["topic"] == "SP01.print" and not q.get("enrichment")}
            page.evaluate("""p => { const s = JSON.parse(localStorage.getItem('csp.v1')); Object.assign(s.progress, p);
                                    localStorage.setItem('csp.v1', JSON.stringify(s)); }""", done)
            page.goto(base)
            page.click('[data-topic="SP01.print"]')
            page.wait_for_selector("text=הנושא בשליטה")
            page.screenshot(path=str(OUT / "12-topic-mastered.png"), full_page=True)
            page.click("#nextTopic")
            qid = page.get_attribute("article[data-qid]", "data-qid")
            assert Q[qid]["topic"] != "SP01.print", qid
            page.goto(base)
            page.click('[data-topic="SP01.print"]')
            page.click("#again")
            assert Q[page.get_attribute("article[data-qid]", "data-qid")]["topic"] == "SP01.print"

            # 8. the exam review card: open to every student, its topics and its own exam; gone after `until`
            rev = next(u for u in DATA["units"] if u.get("review"))
            page.evaluate("localStorage.clear()")
            page.clock.set_fixed_time(f"{rev['review']['until']}T00:00:00")
            page.goto(base)
            page.fill("#code", "champ"); page.click("#go")
            page.wait_for_selector("[data-topic]")
            assert page.locator("#revExam").count() == 0, "the review card must be gone after its date"
            page.clock.set_fixed_time("2026-12-16T21:00:00")
            page.goto(base)
            page.wait_for_selector("#revExam")
            page.screenshot(path=str(OUT / "13-review-card.png"), full_page=True)
            assert page.locator('[data-topic="SP04.if"][disabled]').count() == 1, "SP04 stays locked"
            for t in rev["topics"]:
                page.goto(base)
                page.click(f'[data-topic="{t["id"]}"]')
                walk(page, Q, {"REV1-117": "14-review-draw"}, OUT)
            page.goto(base)
            page.click("#revExam")
            n = 0
            while page.locator("article[data-qid]").count():
                q = Q[page.get_attribute("article[data-qid]", "data-qid")]
                assert q["unit"] == rev["id"], q["id"]
                answer(page, q); n += 1
            page.wait_for_selector("text=ציון:")
            assert n == sum(k for _, k in rev["review"]["exam"]), n
            b.close()
    finally:
        server.terminate()
    if errors:
        print("console errors:", *errors[:10], sep="\n  ")
        return 1
    print("e2e ok; screenshots in", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
