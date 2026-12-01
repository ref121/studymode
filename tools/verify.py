#!/usr/bin/env python3
"""Verify every question in content/*.json and build the site's content.

    python3 tools/verify.py            # verify + write site/content/
    python3 tools/verify.py --strict   # also exit 1 if any question fails (CI on pull requests)

A question reaches the site only if:
  1. its fields are valid (schema),
  2. its code stays inside what the unit teaches (curriculum rules), and
  3. every `verify` entry passes: the answer is recomputed by running the code
     (Python), simulating the turtle (Turtle) or compiling with dotnet (C#).
"""
from __future__ import annotations

import ast
import itertools
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import turtle_sim  # noqa: E402
from curriculum import lint_question  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUT = ROOT / "site" / "content"

TYPES = {"mcq", "tf", "output", "trace", "bug", "parsons", "fill", "pseudo", "state", "opm"}
CHOICE_TYPES = {"mcq", "tf", "bug", "fill", "state", "pseudo"}
PY_TIMEOUT = 5


class Fail(Exception):
    pass


# ---------------------------------------------------------------- runners --
def run_python(code: str, stdin: list[str] | None = None) -> dict:
    """Run real Python 3 in a separate isolated process."""
    try:
        p = subprocess.run([sys.executable, "-I", "-c", code],
                           input="\n".join(stdin or []) + "\n", capture_output=True,
                           text=True, timeout=PY_TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"stdout": "", "error": "Timeout"}
    err = None
    if p.returncode != 0:
        last = (p.stderr.strip().splitlines() or ["Error"])[-1]
        err = last.split(":")[0].strip()
    return {"stdout": norm(p.stdout), "error": err}


def norm(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.rstrip("\n").split("\n"))


def turtle_state(code: str) -> dict:
    t, _ = turtle_sim.run(code)
    return t.state()


def state_matches(state: dict, expect: dict) -> tuple[bool, str]:
    for key, want in expect.items():
        got = state.get(key)
        if isinstance(want, (int, float)) and isinstance(got, (int, float)) and not isinstance(want, bool):
            if key == "heading":
                ok = abs(((got - want) + 180) % 360 - 180) < 1e-6
            else:
                ok = abs(got - want) < 1e-6
        else:
            ok = got == want
        if not ok:
            return False, f"{key}: expected {want!r}, got {got!r}"
    return True, ""


def option_code(entry: dict, option: str) -> str:
    if "variants" in entry:
        if option not in entry["variants"]:
            raise Fail(f"no variant for option {option!r}")
        return entry["variants"][option]
    if "template" in entry:
        return entry["template"].replace("{opt}", option)
    raise Fail("options check needs `variants` or `template`")


# ----------------------------------------------------------------- checks --
def check_entry(q: dict, entry: dict) -> None:
    kind = entry.get("kind")
    code = entry.get("code", q.get("code"))
    stdin = entry.get("stdin", q.get("stdin"))
    answer = q.get("answer")

    if kind == "stdout":
        r = run_python(code, stdin)
        if "expect_error" in entry:
            if r["error"] != entry["expect_error"]:
                raise Fail(f"expected {entry['expect_error']}, got {r['error'] or 'no error'}")
            return
        if r["error"]:
            raise Fail(f"code raised {r['error']}")
        want = norm(entry.get("expect", answer))
        if r["stdout"] != want:
            raise Fail(f"stdout {r['stdout']!r} != answer {want!r}")

    elif kind == "stdout_claim":
        r = run_python(code, stdin)
        if r["error"]:
            raise Fail(f"code raised {r['error']}")
        truth = r["stdout"] == norm(entry["claim"])
        if (answer == "נכון") != truth:
            raise Fail(f"claim is {truth}, answer says {answer}")

    elif kind in ("stdout_options", "turtle_options"):
        passing = []
        for opt in q["options"]:
            src = option_code(entry, opt)
            if kind == "stdout_options":
                r = run_python(src, entry.get("stdin", stdin))
                ok = r["error"] is None and r["stdout"] == norm(entry["expect"])
            else:
                try:
                    ok = state_matches(turtle_state(src), entry["expect"])[0]
                except Exception:  # a broken variant simply does not match
                    ok = False
            if ok:
                passing.append(opt)
        if passing != [answer]:
            raise Fail(f"options that meet the goal: {passing}, expected only [{answer!r}]")

    elif kind == "turtle_option":
        value = turtle_state(code)[entry["field"]]
        values = entry["option_values"]
        same = [o for o in q["options"] if abs((values[o] - value + 180) % 360 - 180) < 1e-6]
        if same != [answer]:
            raise Fail(f"{entry['field']}={value}; matching options {same}, expected [{answer!r}]")

    elif kind == "parsons_turtle":
        lines, order = q["lines"], q["answer"]
        ok, why = state_matches(turtle_state("\n".join(lines[i] for i in order)), entry["expect"])
        if not ok:
            raise Fail("correct order does not reach the goal: " + why)
        if state_matches(turtle_state("\n".join(lines)), entry["expect"])[0] and list(range(len(lines))) != order:
            raise Fail("the shuffled order already reaches the goal")
        unused = [i for i in range(len(lines)) if i not in order]
        for u, pos in itertools.product(unused, range(len(order))):
            alt = list(order)
            alt[pos] = u
            try:
                if state_matches(turtle_state("\n".join(lines[i] for i in alt)), entry["expect"])[0]:
                    raise Fail(f"distractor line {lines[u]!r} also works at position {pos + 1}")
            except Fail:
                raise
            except Exception:
                pass

    elif kind == "trace":
        table = trace_table(code, q["vars"])
        for (line, var) in q["ask"]:
            key = f"{line}:{var}"
            got = table[line - 1][var]
            if got != answer.get(key):
                raise Fail(f"line {line} {var}: computed {got!r}, answer {answer.get(key)!r}")

    elif kind == "ast_call":
        tree = ast.parse(code)
        call = tree.body[0].value
        found = {"object": call.func.value.id, "method": call.func.attr,
                 "parameter": ast.get_source_segment(code, call.args[0])}
        for slot, value in found.items():
            if answer.get(slot) != value:
                raise Fail(f"{slot}: code has {value!r}, answer {answer.get(slot)!r}")

    elif kind == "csharp":
        raise Fail("C# verification runs only in CI with dotnet (stage 2)")

    else:
        raise Fail(f"unknown verify kind {kind!r}")


def trace_table(code: str, names: list[str]) -> list[dict]:
    """Values of `names` after each line (straight-line code only)."""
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
    for f in ("id", "unit", "topic", "type", "prompt", "answer", "hint", "explanation", "verify"):
        if f not in q:
            raise Fail(f"missing field {f}")
    if q["type"] not in TYPES:
        raise Fail(f"unknown type {q['type']}")
    if q["unit"] not in units or q["topic"] not in topics:
        raise Fail("unit/topic not declared in the class file")
    if not q["verify"]:
        raise Fail("every question needs at least one automatic check")
    if q["type"] in CHOICE_TYPES and q["answer"] not in q.get("options", []):
        raise Fail("answer is not one of the options")
    if q["type"] == "tf" and q.get("options") != ["נכון", "לא נכון"]:
        raise Fail("tf options must be ['נכון', 'לא נכון']")
    for opt in q.get("option_hints", {}):
        if opt not in q.get("options", []):
            raise Fail(f"option_hints refers to unknown option {opt!r}")
    if q["type"] == "parsons" and sorted(set(q["answer"])) != sorted(q["answer"]):
        raise Fail("parsons answer repeats a line")


# ------------------------------------------------------------------ build --
def drawing_for(q: dict) -> str | None:
    mode = q.get("drawing")
    if not mode:
        return None
    if q["type"] == "parsons":  # the drawing of the correct order
        return turtle_sim.svg(turtle_sim.run("\n".join(q["lines"][i] for i in q["answer"]))[0])
    if mode in ("before", "after"):
        return turtle_sim.svg(turtle_sim.run(q["code"])[0])
    if mode == "target":
        entry = next(e for e in q["verify"] if e["kind"] == "turtle_options")
        return turtle_sim.svg(turtle_sim.run(option_code(entry, q["answer"]))[0])
    raise Fail(f"unknown drawing mode {mode}")


def public(q: dict) -> dict:
    out = {k: v for k, v in q.items() if k != "verify"}
    svg = drawing_for(q)
    if svg:
        out["svg"] = svg
    if q["type"] == "trace":
        out["table"] = trace_table(q["code"], q["vars"])
    return out


def build_class(path: Path) -> tuple[dict, list[dict]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    units = {u["id"] for u in data["units"]}
    topics = {t["id"] for u in data["units"] for t in u["topics"]}
    seen, kept, report = set(), [], []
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
                check_entry(q, entry)
            kept.append(public(q))
            report.append({"id": qid, "ok": True})
        except Fail as exc:
            report.append({"id": qid, "ok": False, "reason": str(exc)})
        except Exception as exc:  # a crash in a check is a failed check
            report.append({"id": qid, "ok": False, "reason": f"{type(exc).__name__}: {exc}"})
    site = dict(data)
    site["questions"] = kept
    return site, report


def main() -> int:
    strict = "--strict" in sys.argv
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    index, all_ok = {"classes": []}, True
    for path in sorted(CONTENT.glob("*.json")):
        site, report = build_class(path)
        (OUT / path.name).write_text(json.dumps(site, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        index["classes"].append({"id": site["id"], "name": site["name"], "code": site["code"], "file": path.name,
                                 "language": site["language"]})
        bad = [r for r in report if not r["ok"]]
        all_ok &= not bad
        print(f"{path.name}: {len(report) - len(bad)}/{len(report)} questions passed")
        for r in report:
            mark = "PASS" if r["ok"] else "FAIL"
            print(f"  {mark} {r['id']}" + ("" if r["ok"] else f" — {r['reason']}"))
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if (strict and not all_ok) else 0


if __name__ == "__main__":
    raise SystemExit(main())
