"""Helpers for authoring question banks. The banks are written into content/*.json;
tools/verify.py then checks every question independently before it reaches the site."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import turtle_sim  # noqa: E402

DIRS = {0: "ימינה", 90: "למעלה", 180: "שמאלה", 270: "למטה"}


class Bank:
    def __init__(self):
        self.questions: list[dict] = []
        self.counters: dict[str, int] = {}

    def add(self, unit: str, topic: str, qtype: str, prompt: str, hint: str, explanation: str,
            verify: list[dict], **kw) -> dict:
        n = self.counters.get(unit, 100) + 1
        self.counters[unit] = n
        q = {"id": kw.pop("id", f"{unit}-{n:03d}"), "unit": unit, "topic": topic, "type": qtype,
             "core": not kw.get("enrichment", False), "prompt": prompt}
        q.update(kw)
        q.update({"hint": hint, "explanation": explanation, "verify": verify})
        self.questions.append(q)
        return q


def py(code: str, stdin: list[str] | None = None) -> str:
    """Run Python while authoring (to compute an answer). verify.py re-checks it at build time."""
    p = subprocess.run([sys.executable, "-I", "-c", code], input="\n".join(stdin or []) + "\n",
                       capture_output=True, text=True, timeout=5)
    if p.returncode != 0:
        raise RuntimeError(f"authoring code failed: {code!r}\n{p.stderr}")
    return "\n".join(l.rstrip() for l in p.stdout.rstrip("\n").split("\n"))


def py_error(code: str, stdin=None) -> str | None:
    p = subprocess.run([sys.executable, "-I", "-c", code], input="\n".join(stdin or []) + "\n",
                       capture_output=True, text=True, timeout=5)
    if p.returncode == 0:
        return None
    return p.stderr.strip().splitlines()[-1].split(":")[0]


def tstate(code: str) -> dict:
    return turtle_sim.run(code)[0].state()


def fmt_num(v: float) -> str:
    return str(int(v)) if abs(v - round(v)) < 1e-9 else f"{v:.1f}"


def pos_text(x: float, y: float) -> str:
    return f"({fmt_num(x)}, {fmt_num(y)})"
