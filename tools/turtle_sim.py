"""Turtle simulator used to verify Turtle questions and to draw their SVG.

Conventions (same as the graders in python-core-automation):
  - the turtle starts at (0, 0) facing right (heading 0),
  - left() turns counter-clockwise, right() turns clockwise,
  - y grows upwards (the SVG is flipped when drawn).
Only our own question code runs here, never student code.
"""
from __future__ import annotations

import ast
import math

ALIASES = {
    "fd": "forward", "bk": "backward", "back": "backward",
    "rt": "right", "lt": "left",
    "pu": "penup", "up": "penup", "pd": "pendown", "down": "pendown",
    "pencolor": "color", "width": "pensize",
    "ht": "hideturtle", "st": "showturtle",
    "setpos": "goto", "setposition": "goto", "seth": "setheading",
}
TURTLE_MODULES = {"turtle", "ColabTurtle", "ColabTurtlePlus"}
MAX_STEPS = 5000


class Turtle:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0
        self.pen = True
        self.visible = True
        # color / pensize / shape are also method names, so they live here
        self.look = {"color": "black", "pensize": 1, "shape": "classic"}
        self.segments: list[dict] = []
        self.stamps: list[tuple] = []
        self.calls: list[tuple] = []

    def _log(self, name, *args):
        if len(self.calls) >= MAX_STEPS:
            raise RuntimeError("too many turtle steps")
        self.calls.append((name,) + args)

    def _move_to(self, nx, ny):
        if self.pen and (abs(nx - self.x) > 1e-9 or abs(ny - self.y) > 1e-9):
            self.segments.append({"x1": self.x, "y1": self.y, "x2": nx, "y2": ny,
                                  "color": self.look["color"], "width": self.look["pensize"]})
        self.x, self.y = nx, ny

    # ---- movement -------------------------------------------------------
    def forward(self, d):
        self._log("forward", d)
        r = math.radians(self.heading)
        self._move_to(self.x + math.cos(r) * d, self.y + math.sin(r) * d)

    def backward(self, d):
        self._log("backward", d)
        r = math.radians(self.heading)
        self._move_to(self.x - math.cos(r) * d, self.y - math.sin(r) * d)

    def left(self, a):
        self._log("left", a)
        self.heading = (self.heading + a) % 360

    def right(self, a):
        self._log("right", a)
        self.heading = (self.heading - a) % 360

    def setheading(self, a):
        self._log("setheading", a)
        self.heading = a % 360

    def goto(self, x, y=None):
        if y is None:
            x, y = x
        self._log("goto", x, y)
        self._move_to(float(x), float(y))

    def home(self):
        self._log("home")
        self._move_to(0.0, 0.0)
        self.heading = 0.0

    # ---- pen and look ---------------------------------------------------
    def penup(self):
        self._log("penup")
        self.pen = False

    def pendown(self):
        self._log("pendown")
        self.pen = True

    def color(self, *c):
        self._log("color", *c)
        if c:
            self.look["color"] = c[-1]

    def pensize(self, w=None):
        self._log("pensize", w)
        if w is not None:
            self.look["pensize"] = w

    def shape(self, s=None):
        self._log("shape", s)
        if s is not None:
            self.look["shape"] = s

    def hideturtle(self):
        self._log("hideturtle")
        self.visible = False

    def showturtle(self):
        self._log("showturtle")
        self.visible = True

    def stamp(self):
        self._log("stamp")
        self.stamps.append((self.x, self.y, self.heading, self.look["color"]))

    def speed(self, *_):
        self._log("speed")

    def __getattr__(self, name):
        canon = ALIASES.get(name)
        if canon:
            return getattr(self, canon)
        raise AttributeError(f"Turtle has no '{name}'")

    # ---- results --------------------------------------------------------
    def state(self) -> dict:
        def r(v):
            v = round(v, 6)
            return 0.0 if v == 0 else v
        return {
            "x": r(self.x), "y": r(self.y), "heading": r(self.heading) % 360,
            "pen": "down" if self.pen else "up",
            "color": self.look["color"], "pensize": self.look["pensize"],
            "visible": self.visible, "shape": self.look["shape"],
            "segments": len(self.segments), "stamps": len(self.stamps),
            "closed": abs(self.x) < 1e-6 and abs(self.y) < 1e-6,
            "bbox": bbox(self.segments),
            "drawing": drawing_signature(self.segments),
        }


class _FakeModule:
    def __init__(self, turtle):
        self._t = turtle

    def Turtle(self, *a, **k):  # noqa: N802 - mirrors the turtle API
        return self._t

    def Screen(self, *a, **k):  # noqa: N802
        return self

    def __getattr__(self, name):
        return lambda *a, **k: None


def bbox(segments):
    if not segments:
        return None
    xs = [s["x1"] for s in segments] + [s["x2"] for s in segments]
    ys = [s["y1"] for s in segments] + [s["y2"] for s in segments]
    return [round(min(xs), 6), round(min(ys), 6), round(max(xs), 6), round(max(ys), 6)]


def drawing_signature(segments):
    """Order-free description of what is on the canvas (for 'same drawing?')."""
    out = set()
    for s in segments:
        a = (round(s["x1"], 3), round(s["y1"], 3))
        b = (round(s["x2"], 3), round(s["y2"], 3))
        out.add((min(a, b), max(a, b), s["color"]))
    return [[list(a), list(b), c] for a, b, c in sorted(out)]


def run(source: str) -> tuple[Turtle, list[str]]:
    """Run question code. Returns the turtle and printed lines."""
    t = Turtle()
    tree = ast.parse(source)
    body = []
    env: dict = {"t": t}
    for stmt in tree.body:
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in stmt.names] if isinstance(stmt, ast.Import) else [stmt.module or ""]
            if any(n.split(".")[0] in TURTLE_MODULES for n in names):
                if isinstance(stmt, ast.Import):
                    for a in stmt.names:
                        env[a.asname or a.name.split(".")[0]] = _FakeModule(t)
                continue
        body.append(stmt)
    tree.body = body
    printed: list[str] = []
    env["print"] = lambda *a, sep=" ", end="\n": printed.append(sep.join(str(x) for x in a))
    exec(compile(tree, "<question>", "exec"), env, env)  # trusted: our own content
    return t, printed


# ---- SVG -------------------------------------------------------------------
def svg(t: Turtle, size: int = 220, show_start: bool = True) -> str:
    pts = [(0.0, 0.0), (t.x, t.y)]
    for s in t.segments:
        pts += [(s["x1"], s["y1"]), (s["x2"], s["y2"])]
    minx = min(p[0] for p in pts); maxx = max(p[0] for p in pts)
    miny = min(p[1] for p in pts); maxy = max(p[1] for p in pts)
    pad = 22
    w = max(maxx - minx, 60); h = max(maxy - miny, 60)
    cx = (minx + maxx) / 2; cy = (miny + maxy) / 2
    vb = f"{cx - w / 2 - pad:.1f} {-(cy + h / 2) - pad:.1f} {w + 2 * pad:.1f} {h + 2 * pad:.1f}"
    k = max(w, h) / 160  # keeps strokes and markers the same size on screen
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{size}" '
             f'role="img" aria-label="ציור הצב">']
    for s in t.segments:
        parts.append(f'<line x1="{s["x1"]:.2f}" y1="{-s["y1"]:.2f}" x2="{s["x2"]:.2f}" y2="{-s["y2"]:.2f}" '
                     f'stroke="{s["color"]}" stroke-width="{max(2.0, float(s["width"])) * k:.2f}" '
                     f'stroke-linecap="round"/>')
    if show_start:
        parts.append(f'<circle cx="0" cy="0" r="{3.5 * k:.2f}" fill="#9aa0a6"/>')
    if t.visible:
        r = math.radians(t.heading)
        L = 12 * k
        tip = (t.x + math.cos(r) * L, -(t.y + math.sin(r) * L))
        l1 = (t.x + math.cos(r + 2.5) * L * .75, -(t.y + math.sin(r + 2.5) * L * .75))
        l2 = (t.x + math.cos(r - 2.5) * L * .75, -(t.y + math.sin(r - 2.5) * L * .75))
        parts.append(f'<polygon points="{tip[0]:.2f},{tip[1]:.2f} {l1[0]:.2f},{l1[1]:.2f} '
                     f'{l2[0]:.2f},{l2[1]:.2f}" fill="#1a7f37"/>')
    parts.append("</svg>")
    return "".join(parts)
