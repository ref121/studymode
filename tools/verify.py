#!/usr/bin/env python3
"""Verify every question in content/*.json and build the site's content.

    python3 tools/verify.py            # verify + write site/content/
    python3 tools/verify.py --strict   # also exit 1 if any question fails (CI on pull requests)
    python3 tools/verify.py --only grade8-python

A question reaches the site only if:
  1. its fields are valid (schema),
  2. its code stays inside what the unit teaches (curriculum rules), and
  3. every `verify` entry passes: the answer is recomputed by running the code
     (Python 3), simulating the turtle (Turtle) or compiling and running it with dotnet (C#).
Checks also make sure that every wrong option really is wrong.
"""
from __future__ import annotations

import ast
import itertools
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import csharp_runner  # noqa: E402
import turtle_sim  # noqa: E402
from curriculum import lint_question  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUT = ROOT / "site" / "content"

TYPES = {
    # common
    "mcq", "tf", "output", "trace", "bug", "parsons", "fill", "value",
    # grade 8 (Python / Turtle)
    "pseudo", "state", "draw", "opm",
    # grade 10 (C#)
    "cond", "loop", "memory",
    # extra
    "reverse",
}
CHOICE_TYPES = {"mcq", "tf", "bug", "state", "draw", "reverse"}
BLANK_TYPES = {"fill", "cond", "loop"}
PY_TIMEOUT = 5
BLANK = re.compile(r"\[\[(\d+)\]\]")


class Fail(Exception):
    pass


# ---------------------------------------------------------------- runners --
def norm(text: str) -> str:
    return csharp_runner.normalize(str(text))


class Runner:
    """Runs code in the class's language. C# runs in two passes: the first pass
    only collects snippets, they are compiled and run together, and the second
    pass reads the results."""

    def __init__(self, lang: str):
        self.lang = lang
        self.collecting = lang == "csharp"
        self.pending: dict[str, tuple[str, str]] = {}
        self.results: dict[str, str] = {}

    def run(self, code: str, stdin: list[str] | None = None) -> dict:
        stdin_text = "\n".join(stdin or []) + ("\n" if stdin else "")
        if self.lang == "python":
            return run_python(code, stdin_text)
        key = f"k{abs(hash((code, stdin_text)))}"
        if self.collecting:
            self.pending[key] = (code, stdin_text)
            return {"stdout": "", "error": "Collecting"}
        raw = self.results.get(key, "COMPILE_ERROR")
        if raw == "COMPILE_ERROR":
            return {"stdout": "", "error": "CompileError"}
        if "UNCAUGHT:" in raw:
            out, err = raw.split("UNCAUGHT:", 1)
            return {"stdout": norm(out), "error": err.strip()}
        return {"stdout": raw, "error": None}

    def finish_collecting(self):
        if self.lang == "csharp":
            if not csharp_runner.available():
                raise SystemExit("dotnet is needed to verify C# questions (it runs in CI).")
            self.results = csharp_runner.run_all(self.pending)
            self.collecting = False

    def print_stmt(self, expr: str) -> str:
        return f"print({expr})" if self.lang == "python" else f"Console.WriteLine({expr});"


def run_python(code: str, stdin_text: str) -> dict:
    try:
        p = subprocess.run([sys.executable, "-I", "-c", code], input=stdin_text,
                           capture_output=True, text=True, timeout=PY_TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"stdout": "", "error": "Timeout"}
    err = None
    if p.returncode != 0:
        last = (p.stderr.strip().splitlines() or ["Error"])[-1]
        err = last.split(":")[0].strip()
    return {"stdout": norm(p.stdout), "error": err}


def turtle_state(code: str) -> dict:
    return turtle_sim.run(code)[0].state()


def state_matches(state: dict, expect: dict) -> tuple[bool, str]:
    for key, want in expect.items():
        got = state.get(key)
        if isinstance(want, (int, float)) and isinstance(got, (int, float)) and not isinstance(want, bool):
            ok = (abs(((got - want) + 180) % 360 - 180) < 1e-6) if key == "heading" else abs(got - want) < 1e-6
        else:
            ok = got == want
        if not ok:
            return False, f"{key}: expected {want!r}, got {got!r}"
    return True, ""


def goal_reached(R: Runner, entry: dict, code: str, stdin=None) -> bool:
    """Does `code` reach the entry's goal? Goal = turtle state, output, error, or several input/output cases."""
    if "cases" in entry:
        return all([goal_reached(R, c, code, c.get("stdin")) for c in entry["cases"]])  # list: collect every case
    if "turtle" in entry:
        try:
            return state_matches(turtle_state(code), entry["turtle"])[0]
        except Exception:
            return False
    r = R.run(code, stdin)
    if "expect_error" in entry:
        return r["error"] == entry["expect_error"]
    return r["error"] is None and r["stdout"] == norm(entry["expect"])


def option_code(entry: dict, option: str) -> str:
    if "variants" in entry:
        if option not in entry["variants"]:
            raise Fail(f"no variant for option {option!r}")
        return entry["variants"][option]
    if "template" in entry:
        return entry["template"].replace("{opt}", option)
    raise Fail("options check needs `variants` or `template`")


def fill_blanks(code: str, values: list[str]) -> str:
    return BLANK.sub(lambda m: values[int(m.group(1))], code)


# ----------------------------------------------------------------- checks --
def check_entry(R: Runner, q: dict, entry: dict) -> None:
    kind = entry.get("kind")
    code = entry.get("code", q.get("code"))
    stdin = entry.get("stdin", q.get("stdin"))
    answer = q.get("answer")

    if kind == "stdout":
        r = R.run(code, stdin)
        if "expect_error" in entry:
            if r["error"] != entry["expect_error"] and not R.collecting:
                raise Fail(f"expected {entry['expect_error']}, got {r['error'] or 'no error'}")
            return
        if R.collecting:
            return
        if r["error"]:
            raise Fail(f"code raised {r['error']}")
        want = norm(entry.get("expect", answer))
        if r["stdout"] != want:
            raise Fail(f"output {r['stdout']!r} != expected {want!r}")

    elif kind == "stdout_claim":
        r = R.run(code, stdin)
        if R.collecting:
            return
        if r["error"]:
            raise Fail(f"code raised {r['error']}")
        truth = r["stdout"] == norm(entry["claim"])
        if (answer == "נכון") != truth:
            raise Fail(f"claim is {truth}, answer says {answer}")

    elif kind == "options":  # each option as code; only the answer reaches the goal
        passing = [o for o in q["options"] if goal_reached(R, entry, option_code(entry, o), entry.get("stdin", stdin))]
        if not R.collecting and passing != [answer]:
            raise Fail(f"options that reach the goal: {passing}, expected only [{answer!r}]")

    elif kind == "blanks":  # fill / cond / loop
        blanks = q["blanks"]
        right = [b["answer"] for b in blanks]
        if not goal_reached(R, entry, fill_blanks(q["code"], right), stdin) and not R.collecting:
            raise Fail("the correct blanks do not reach the goal")
        for i, b in enumerate(blanks):
            for opt in b["options"]:
                if opt == b["answer"]:
                    continue
                vals = list(right); vals[i] = opt
                if goal_reached(R, entry, fill_blanks(q["code"], vals), stdin) and not R.collecting:
                    raise Fail(f"blank {i + 1}: wrong option {opt!r} also works")

    elif kind == "inputs":  # reverse engineering: which input gives the output?
        passing = [o for o in q["options"] if goal_reached(R, entry, code, o.split("\n"))]
        if not R.collecting and passing != [answer]:
            raise Fail(f"inputs that give the output: {passing}, expected only [{answer!r}]")

    elif kind == "value":
        r = R.run(code + "\n" + R.print_stmt(entry["expr"]), stdin)
        if R.collecting:
            return
        if r["error"] or r["stdout"] != norm(answer):
            raise Fail(f"{entry['expr']} is {r['stdout']!r} ({r['error']}), answer {answer!r}")

    elif kind == "input_count":  # how many times does the program ask for input? (the fewest lines it runs with)
        need = next((k for k in range(8) if R.run(code, [f"v{i}" for i in range(k)])["error"] is None), None)
        if R.collecting:
            return
        same = [o for o in q["options"] if entry["option_counts"][o] == need]
        if same != [answer]:
            raise Fail(f"the program reads input {need} times; matching options {same}, expected [{answer!r}]")

    elif kind == "turtle_option":
        st = turtle_state(code)
        field, values = entry["field"], entry["option_values"]
        value = [st["x"], st["y"]] if field == "pos" else st[field]

        def same_value(v):
            if field == "heading":
                return abs((v - value + 180) % 360 - 180) < 1e-6
            if field == "pos":
                return abs(v[0] - value[0]) < 1e-6 and abs(v[1] - value[1]) < 1e-6
            return v == value
        same = [o for o in q["options"] if same_value(values[o])]
        if same != [answer]:
            raise Fail(f"{entry['field']}={value}; matching options {same}, expected [{answer!r}]")

    elif kind == "turtle_claim":
        st = turtle_state(code)
        claim = dict(entry["claim"])
        below = claim.pop("below", None)
        truth = state_matches(st, claim)[0]
        if below is not None:
            truth = truth and st["bbox"] is not None and (st["bbox"][3] <= 1e-9) == below
        if (answer == "נכון") != truth:
            raise Fail(f"claim is {truth}, answer says {answer}")

    elif kind == "draw":
        target = turtle_state(code)["drawing"]
        same = [o for o in q["options"] if turtle_state(q["option_code"][o])["drawing"] == target]
        if same != [answer]:
            raise Fail(f"options with the same drawing: {same}, expected [{answer!r}]")

    elif kind == "parsons":
        lines, order = q["lines"], q["answer"]
        if not goal_reached(R, entry, "\n".join(lines[i] for i in order), stdin):
            if not R.collecting:
                raise Fail("the correct order does not reach the goal")
        if "turtle" in entry or q.get("lang_check_shuffle", True):
            if list(range(len(lines))) != order and len(set(lines)) == len(lines) \
                    and goal_reached(R, entry, "\n".join(lines), stdin) and not R.collecting:
                raise Fail("the shuffled order already reaches the goal")
        unused = [i for i in range(len(lines)) if i not in order]
        for u, pos in itertools.product(unused, range(len(order))):
            alt = list(order); alt[pos] = u
            if goal_reached(R, entry, "\n".join(lines[i] for i in alt), stdin) and not R.collecting:
                raise Fail(f"distractor line {lines[u]!r} also works at position {pos + 1}")

    elif kind == "bugline":  # the code as given misses the goal; fixing the bug line reaches it
        lines = q["lines"]
        if goal_reached(R, entry, "\n".join(lines), stdin) and not R.collecting:
            raise Fail("the code already works; there is no bug")
        fixed = list(lines); fixed[q["answer"]] = entry["fix"]
        if not goal_reached(R, entry, "\n".join(fixed), stdin) and not R.collecting:
            raise Fail("fixing the marked line does not make the code work")

    elif kind == "trace":
        table = trace_table(code, q["vars"])
        for (line, var) in q["ask"]:
            got = table[line - 1][var]
            if got != answer.get(f"{line}:{var}"):
                raise Fail(f"line {line} {var}: computed {got!r}, answer {answer.get(f'{line}:{var}')!r}")

    elif kind == "ast_call":
        call = ast.parse(code).body[0].value
        found = {"object": call.func.value.id, "method": call.func.attr,
                 "parameter": ast.get_source_segment(code, call.args[0])}
        for slot, value in found.items():
            if answer.get(slot) != value:
                raise Fail(f"{slot}: code has {value!r}, answer {answer.get(slot)!r}")

    elif kind == "memory":
        check, expect = memory_check(q)
        r = R.run(code + "\n" + check, stdin)
        if R.collecting:
            return
        if r["error"] or r["stdout"] != expect:
            got = r["stdout"].split("\n")
            want = expect.split("\n")
            diff = [w for g, w in itertools.zip_longest(got, want) if g != w][:3]
            raise Fail(f"memory picture differs from the program ({r['error'] or ''}): {diff}")

    else:
        raise Fail(f"unknown verify kind {kind!r}")


def memory_check(q: dict) -> tuple[str, str]:
    """C# code printing every value and reference in the memory picture, and the expected text."""
    m = q["memory"]
    objs = {o["id"]: o for o in m.get("objects", [])}
    lines, expect = [], []
    for v in m.get("vars", []):
        if "ref" in v:
            if v["ref"] is None:
                lines.append(f'Console.WriteLine({v["name"]} == null ? "null" : "obj");'); expect.append("null")
            else:
                lines.append(f'Console.WriteLine(ReferenceEquals((object){v["name"]}, (object){objs[v["ref"]]["expr"]}) ? "{v["ref"]}" : "?");')
                expect.append(v["ref"])
        else:
            lines.append(f'Console.WriteLine({v["name"]});'); expect.append(str(v["value"]))
    for o in objs.values():
        if o["kind"] == "array":
            lines.append(f'Console.WriteLine({o["expr"]}.Length);'); expect.append(str(len(o["cells"])))
            for i, c in enumerate(o["cells"]):
                if isinstance(c, dict):
                    lines.append(f'Console.WriteLine(ReferenceEquals((object){o["expr"]}[{i}], (object){objs[c["ref"]]["expr"]}) ? "{c["ref"]}" : "?");' if c["ref"] else f'Console.WriteLine({o["expr"]}[{i}] == null ? "null" : "obj");')
                    expect.append(c["ref"] or "null")
                else:
                    lines.append(f'Console.WriteLine({o["expr"]}[{i}]);'); expect.append(str(c))
        else:
            for name, val in o["fields"]:
                if isinstance(val, dict):
                    lines.append(f'Console.WriteLine(ReferenceEquals((object){o["expr"]}.{name}, (object){objs[val["ref"]]["expr"]}) ? "{val["ref"]}" : "?");' if val["ref"] else f'Console.WriteLine({o["expr"]}.{name} == null ? "null" : "obj");')
                    expect.append(val["ref"] or "null")
                else:
                    lines.append(f'Console.WriteLine({o["expr"]}.{name});'); expect.append(str(val))
    ids = list(objs)
    for a, b in itertools.combinations(ids, 2):  # objects in the picture are really different objects
        lines.append(f'Console.WriteLine(ReferenceEquals((object){objs[a]["expr"]}, (object){objs[b]["expr"]}) ? "same" : "diff");')
        expect.append("diff")
    return "\n".join(lines), "\n".join(expect)


def trace_table(code: str, names: list[str]) -> list[dict]:
    """Values of `names` after each line (straight-line Python only)."""
    lines = code.split("\n")
    rows = []
    for i in range(1, len(lines) + 1):
        env: dict = {}
        exec("\n".join(lines[:i]), {"__builtins__": __builtins__}, env)  # trusted content
        rows.append({n: (repr(env[n]) if isinstance(env.get(n), str) else str(env[n])) if n in env else ""
                     for n in names})
    return rows


# ----------------------------------------------------------------- schema --
def check_schema(q: dict, topics: set[str], units: set[str]) -> None:
    for f in ("id", "unit", "topic", "type", "prompt", "hint", "explanation", "verify"):
        if f not in q:
            raise Fail(f"missing field {f}")
    if q["type"] not in TYPES:
        raise Fail(f"unknown type {q['type']}")
    if q["unit"] not in units or q["topic"] not in topics:
        raise Fail("unit/topic not declared in the class file")
    if not q["verify"]:
        raise Fail("every question needs at least one automatic check")
    if q["type"] in BLANK_TYPES:
        if "blanks" not in q:
            raise Fail("fill questions need `blanks`")
        if sorted({int(x) for x in BLANK.findall(q["code"])}) != list(range(len(q["blanks"]))):
            raise Fail("code [[i]] markers do not match the blanks")
        for b in q["blanks"]:
            if b["answer"] not in b["options"] or len(set(b["options"])) != len(b["options"]):
                raise Fail("a blank's answer is not among its options (or options repeat)")
    elif q.get("lines"):
        if q["type"] == "bug" and not (isinstance(q.get("answer"), int) and 0 <= q["answer"] < len(q["lines"])):
            raise Fail("bug line answer must be a line index")
    elif q["type"] in CHOICE_TYPES or (q["type"] == "pseudo" and "options" in q):
        if q.get("answer") not in q.get("options", []):
            raise Fail("answer is not one of the options")
        if len(set(q["options"])) != len(q["options"]):
            raise Fail("options repeat")
    elif "answer" not in q and q["type"] != "memory":
        raise Fail("missing answer")
    if q["type"] == "tf" and q.get("options") != ["נכון", "לא נכון"]:
        raise Fail("tf options must be ['נכון', 'לא נכון']")
    for opt in q.get("option_hints", {}):
        if opt not in q.get("options", []) and not any(opt in b["options"] for b in q.get("blanks", [])):
            raise Fail(f"option_hints refers to unknown option {opt!r}")
    if q["type"] == "memory":
        ask = q.get("ask", [])
        if not ask:
            raise Fail("memory questions need `ask`")


# ------------------------------------------------------------------ build --
def drawing_for(q: dict) -> str | None:
    mode = q.get("drawing")
    if not mode:
        return None
    if "lines" in q and isinstance(q.get("answer"), list):  # ordering: the drawing of the correct order
        return turtle_sim.svg(turtle_sim.run("\n".join(q["lines"][i] for i in q["answer"]))[0])
    if mode in ("before", "after"):
        return turtle_sim.svg(turtle_sim.run(q["code"])[0])
    if mode == "target":
        if q.get("blanks"):
            return turtle_sim.svg(turtle_sim.run(fill_blanks(q["code"], [b["answer"] for b in q["blanks"]]))[0])
        entry = next(e for e in q["verify"] if e["kind"] == "options")
        return turtle_sim.svg(turtle_sim.run(option_code(entry, q["answer"]))[0])
    raise Fail(f"unknown drawing mode {mode}")


def public(q: dict) -> dict:
    out = {k: v for k, v in q.items() if k not in ("verify", "option_code", "source")}
    svg = drawing_for(q)
    if svg:
        out["svg"] = svg
    if q["type"] == "draw":
        out["option_svgs"] = {o: turtle_sim.svg(turtle_sim.run(q["option_code"][o])[0], size=150, show_start=True)
                              for o in q["options"]}
    if q["type"] == "trace" and "table" not in q and any(e["kind"] == "trace" for e in q["verify"]):
        out["table"] = trace_table(q["code"], q["vars"])
    return out


def build_class(path: Path) -> tuple[dict, list[dict]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    units = {u["id"] for u in data["units"]}
    topics = {t["id"] for u in data["units"] for t in u["topics"]}
    R = Runner(data["language"])
    passes = [True, False] if R.collecting else [False]
    report: dict[str, dict] = {}
    kept: list[dict] = []
    for collect in passes:
        if not collect:
            R.finish_collecting()
        seen = set()
        for q in data["questions"]:
            qid = q.get("id", "?")
            try:
                if qid in seen:
                    raise Fail("duplicate id")
                seen.add(qid)
                check_schema(q, topics, units)
                problems = lint_question(q, data["settings"].get("core_rules"))
                if problems:
                    raise Fail("curriculum: " + "; ".join(problems))
                for entry in q["verify"]:
                    check_entry(R, q, entry)
                if not collect:
                    kept.append(public(q))
                    report[qid] = {"id": qid, "ok": True}
            except Fail as exc:
                if not collect:
                    report[qid] = {"id": qid, "ok": False, "reason": str(exc)}
            except Exception as exc:  # a crash in a check is a failed check
                if not collect:
                    report[qid] = {"id": qid, "ok": False, "reason": f"{type(exc).__name__}: {exc}"}
    site = dict(data)
    site["questions"] = kept
    return site, list(report.values())


def main() -> int:
    strict = "--strict" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    OUT.mkdir(parents=True, exist_ok=True)
    if not only:
        shutil.rmtree(OUT); OUT.mkdir(parents=True)
    index_path = OUT / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if only and index_path.exists() else {"classes": []}
    all_ok = True
    site_cfg = CONTENT / "site.json"
    if site_cfg.exists():
        cfg = json.loads(site_cfg.read_text(encoding="utf-8"))
        for key in ("teacher", "analytics"):
            if key in cfg:
                index[key] = {k: v for k, v in cfg[key].items() if k != "note"}
    for path in sorted(CONTENT.glob("*.json")):
        if path.name == "site.json":
            continue
        if only and path.stem != only:
            continue
        site, report = build_class(path)
        (OUT / path.name).write_text(json.dumps(site, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        index["classes"] = [c for c in index["classes"] if c["id"] != site["id"]] + [
            {"id": site["id"], "name": site["name"], "code": site["code"], "file": path.name, "language": site["language"]}]
        bad = [r for r in report if not r["ok"]]
        all_ok &= not bad
        print(f"{path.name}: {len(report) - len(bad)}/{len(report)} questions passed")
        for r in bad:
            print(f"  FAIL {r['id']} — {r['reason']}")
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if (strict and not all_ok) else 0


if __name__ == "__main__":
    raise SystemExit(main())
