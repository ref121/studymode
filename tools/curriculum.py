"""Curriculum rules: a question may use only what its unit (or an earlier one) teaches.

Rules are named in the class file (`settings.core_rules`). Each rule set lists,
for every language feature, the unit that introduces it, plus features that are
never allowed and features allowed only in questions marked `"enrichment": true`.
"""
from __future__ import annotations

import ast

RULES = {
    "grade8-core": {
        "order": ["SP01", "SP02", "SP03", "SP04", "SP05"],
        "introduced": {
            "print": "SP01", "def": "SP01", "call_own_function": "SP01", "arithmetic": "SP01",
            "turtle": "SP02",
            "assign": "SP03", "input": "SP03", "convert": "SP03",
            "math": "SP03", "bool_value": "SP03",
            "if": "SP04", "compare": "SP04", "logic": "SP04",
            "for": "SP05", "range": "SP05",
        },
        "never": {"break", "continue"},
        "enrichment_only": {"while", "nested_loop", "random", "global", "list", "string_topic",
                            "function_params", "return_value", "events", "lambda"},
    },
}

TURTLE_OBJECTS = {"t", "turtle"}
TURTLE_METHODS = {"forward", "fd", "backward", "bk", "back", "left", "lt", "right", "rt", "penup", "pu", "up",
                  "pendown", "pd", "down", "color", "pencolor", "pensize", "width", "shape", "stamp", "hideturtle",
                  "ht", "showturtle", "st", "goto", "setpos", "setposition", "setheading", "seth", "home", "speed",
                  "Turtle", "Screen"}
EVENT_NAMES = {"onclick", "onkey", "onkeypress", "onscreenclick", "listen", "ontimer", "mainloop"}


def features(tree: ast.AST) -> set[str]:
    found: set[str] = set()
    own_functions = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Break):
            found.add("break")
        elif isinstance(node, ast.Continue):
            found.add("continue")
        elif isinstance(node, ast.Global):
            found.add("global")
        elif isinstance(node, (ast.List, ast.ListComp, ast.Dict, ast.Set)):
            found.add("list")
        elif isinstance(node, ast.Subscript):
            found.add("string_topic")
        elif isinstance(node, ast.Lambda):
            found.add("lambda")
        elif isinstance(node, ast.FunctionDef):
            found.add("def")
            if node.args.args or node.args.vararg or node.args.kwonlyargs:
                found.add("function_params")
        elif isinstance(node, ast.Return) and node.value is not None:
            found.add("return_value")
        elif isinstance(node, (ast.Assign, ast.AugAssign)):
            found.add("assign")
        elif isinstance(node, ast.BinOp):
            found.add("arithmetic")
        elif isinstance(node, ast.If):
            found.add("if")
        elif isinstance(node, ast.Compare):
            found.add("compare")
        elif isinstance(node, (ast.BoolOp,)) or (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not)):
            found.add("logic")
        elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
            found.add("bool_value")
        elif isinstance(node, ast.For):
            found.add("for")
            if any(isinstance(n, (ast.For, ast.While)) for n in ast.walk(node) if n is not node):
                found.add("nested_loop")
        elif isinstance(node, ast.While):
            found.add("while")
            if any(isinstance(n, (ast.For, ast.While)) for n in ast.walk(node) if n is not node):
                found.add("nested_loop")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for n in names:
                top = n.split(".")[0]
                found.add({"math": "math", "random": "random"}.get(top, "turtle"))
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name):
                if f.id == "print":
                    found.add("print")
                elif f.id == "input":
                    found.add("input")
                elif f.id in ("int", "float", "str"):
                    found.add("convert")
                elif f.id == "range":
                    found.add("range")
                elif f.id in own_functions:
                    found.add("call_own_function")
            elif isinstance(f, ast.Attribute):
                base = f.value.id if isinstance(f.value, ast.Name) else None
                if f.attr in EVENT_NAMES:
                    found.add("events")
                elif base in TURTLE_OBJECTS or (base and f.attr in TURTLE_METHODS):
                    found.add("turtle")
                elif base == "math":
                    found.add("math")
                elif base == "random":
                    found.add("random")
                else:
                    found.add("string_topic")  # e.g. "abc".upper()
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "math":
            found.add("math")
    return found


def sources(q: dict) -> list[str]:
    out = []
    code = q.get("code")
    if code and "[[" in code and q.get("blanks"):
        import re
        fill = lambda vals: re.sub(r"\[\[(\d+)\]\]", lambda m: vals[int(m.group(1))], code)
        right = [b["answer"] for b in q["blanks"]]
        out.append(fill(right))
        for i, b in enumerate(q["blanks"]):
            for o in b["options"]:
                vals = list(right); vals[i] = o
                out.append(fill(vals))
    elif code and "____" not in code:
        out.append(code)
    if q.get("lines"):
        out.append("\n".join(q["lines"]))
    for entry in q.get("verify", []):
        if "code" in entry:
            out.append(entry["code"])
        out.extend(entry.get("variants", {}).values())
        if "template" in entry:
            out.extend(entry["template"].replace("{opt}", o) for o in q.get("options", []))
    return out


def lint_question(q: dict, rule_name: str | None) -> list[str]:
    if not rule_name:
        return []
    rules = RULES[rule_name]
    unit = q.get("lint_unit", q["unit"])  # a review unit is checked as the last unit it reviews
    unit_pos = rules["order"].index(unit) if unit in rules["order"] else len(rules["order"])
    used: set[str] = set()
    for src in sources(q):
        try:
            used |= features(ast.parse(src))
        except SyntaxError:
            continue  # a fill-in option may be intentionally invalid; the verify step judges it
    problems = []
    for feat in sorted(used):
        if feat in rules["never"]:
            problems.append(f"`{feat}` is never allowed")
        elif feat in rules["enrichment_only"] and not q.get("enrichment"):
            problems.append(f"`{feat}` is enrichment only (mark the question \"enrichment\": true)")
        elif feat in rules["introduced"] and rules["order"].index(rules["introduced"][feat]) > unit_pos:
            problems.append(f"`{feat}` is taught only in {rules['introduced'][feat]}")
    return problems
