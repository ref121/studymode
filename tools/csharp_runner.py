"""Compile and run many C# snippets with the real .NET compiler in one build.

Same approach as the verifiers in csharp-classroom-automation:
  - each snippet runs inside its own method, with Console output captured,
  - classes declared in a snippet are moved out of the method; a class whose
    text is identical everywhere is declared once in the global namespace,
    otherwise the snippet gets a namespace of its own,
  - culture he-IL (as on the students' computers); invisible bidi marks and
    trailing spaces are ignored when comparing.
If the whole batch does not compile, snippets are compiled one by one so a
single bad question cannot block the rest.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import shutil
import subprocess
import tempfile
from pathlib import Path

PROJECT = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net{ver}</TargetFramework>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <NoWarn>CS0162;CS0219;CS0168;CS1717;CS0665;CS8321;CS0414;CS0169;CS0649</NoWarn>
  </PropertyGroup>
</Project>
"""
USINGS = "using System;\nusing System.Collections.Generic;\nusing System.Globalization;\nusing System.IO;\nusing System.Text.Json;\n"
MAIN = """
class __LimitedWriter : StringWriter
{
    // A wrong option can make a loop print forever: stop it instead of running out of memory.
    public override void Write(char value) { if (GetStringBuilder().Length > 100000) throw new IOException("OutputLimit"); base.Write(value); }
    public override void Write(string value) { if (GetStringBuilder().Length > 100000) throw new IOException("OutputLimit"); base.Write(value); }
    public override void Write(char[] buffer, int index, int count) { if (GetStringBuilder().Length > 100000) throw new IOException("OutputLimit"); base.Write(buffer, index, count); }
}

static class __Bank
{
    static (string, bool) Run(Action action, string input)
    {
        var writer = new __LimitedWriter();
        var original = Console.Out;
        var originalIn = Console.In;
        Console.SetOut(writer);
        Console.SetIn(new StringReader(input));
        var task = System.Threading.Tasks.Task.Run(() =>
        {
            try { action(); }
            catch (Exception e) { try { writer.GetStringBuilder().Append("UNCAUGHT:" + e.GetType().Name); } catch { } }
        });
        bool done = task.Wait(4000);
        Console.SetOut(original);
        Console.SetIn(originalIn);
        return (writer.ToString(), done);
    }

    static void Main()
    {
        // Hebrew Windows (as on the students' computers): he-IL, with a plain "-" sign as in Windows' NLS data
        // (ICU's he-IL adds an invisible mark, so int.Parse("-1") would fail).
        var culture = new CultureInfo("he-IL");
        culture.NumberFormat.NegativeSign = "-";
        CultureInfo.CurrentCulture = culture;
        var results = new Dictionary<string, string>();
        var jobs = new List<(string, Action, string)>
        {
%CALLS%
        };
        foreach (var (key, action, input) in jobs)
        {
            var (output, done) = Run(action, input);
            results[key] = done ? output : "TIMEOUT";
            if (!done)
                break;  // a runaway thread is still going: stop here, the rest run in a new process
        }
        Console.WriteLine("__RESULTS__" + JsonSerializer.Serialize(results));
        Environment.Exit(0);
    }
}
"""
NUGET = '<?xml version="1.0" encoding="utf-8"?>\n<configuration><packageSources><clear /></packageSources></configuration>\n'
CLASS_START = re.compile(r"^(?:public\s+|internal\s+)?(?:static\s+)?class\s+(\w+)")
BIDI = dict.fromkeys(map(ord, "‎‏‪‫‬‭‮⁦⁧⁨⁩"))


def normalize(text: str) -> str:
    lines = [line.rstrip() for line in text.translate(BIDI).replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


def split(code: str) -> tuple[list[tuple[str, str]], str]:
    lines, classes, rest, i = code.split("\n"), [], [], 0
    while i < len(lines):
        m = CLASS_START.match(lines[i])
        if not m:
            rest.append(lines[i]); i += 1; continue
        start, depth, opened = i, 0, False
        while i < len(lines):
            depth += lines[i].count("{") - lines[i].count("}")
            opened |= "{" in lines[i]
            i += 1
            if opened and depth == 0:
                break
        classes.append((m.group(1), "\n".join(lines[start:i])))
    return classes, "\n".join(rest).strip("\n")


def _program(snippets: dict) -> tuple[str, list[tuple[int, int, str]]]:
    """All classes are global (so Console.WriteLine(obj) prints the plain class name).
    Callers make sure class names do not clash inside one program.
    Returns the program and (first line, last line, key) for every snippet's code."""
    head = USINGS
    blocks, calls, declared, spans = [], [], {}, []
    line = head.count("\n") + 1
    for n, (key, item) in enumerate(snippets.items()):
        code, stdin = item if isinstance(item, tuple) else (item, "")
        classes, body = split(code)
        start = line
        for name, text in classes:
            if name not in declared:
                declared[name] = text
                blocks.append(text)
                line += text.count("\n") + 2
        block = f"static class S{n}\n{{\n    public static void Go()\n    {{\n{body}\n    }}\n}}"
        blocks.append(block)
        line += block.count("\n") + 2
        spans.append((start, line - 1, key))
        calls.append(f'            ({json.dumps(key)}, S{n}.Go, {json.dumps(stdin)}),')
    return head + "\n\n".join(blocks) + MAIN.replace("%CALLS%", "\n".join(calls)), spans


def _groups(snippets: dict[str, str]) -> list[dict[str, str]]:
    """Split snippets into programs where each class name has one text only."""
    groups: list[tuple[dict[str, str], dict[str, str]]] = []
    for key, item in snippets.items():
        code = item[0] if isinstance(item, tuple) else item
        classes = dict(split(code)[0])
        for members, names in groups:
            if all(names.get(n, t) == t for n, t in classes.items()):
                members[key] = item; names.update(classes); break
        else:
            groups.append(({key: item}, dict(classes)))
    return [m for m, _ in groups]


def _sdk_version() -> str:
    out = subprocess.run(["dotnet", "--version"], capture_output=True, text=True).stdout.strip()
    return out.split(".")[0] + ".0"


ERROR_LINE = re.compile(r"Program\.cs\((\d+),\d+\): error")


def _build_and_run(snippets: dict, work: Path) -> tuple[dict | None, set]:
    """Returns (results, keys whose code does not compile)."""
    work.mkdir(parents=True, exist_ok=True)
    (work / "Check.csproj").write_text(PROJECT.replace("{ver}", _sdk_version()), encoding="utf-8")
    # no package sources: a console app needs no packages, and offline machines can still build
    (work / "nuget.config").write_text(NUGET, encoding="utf-8")
    program, spans = _program(snippets)
    (work / "Program.cs").write_text(program, encoding="utf-8")
    t0 = time.time()
    run = subprocess.run(["dotnet", "run", "--project", str(work), "-c", "Release"],
                         capture_output=True, text=True, timeout=900)
    if os.environ.get("CS_DEBUG"):
        print(f"[cs] build {work.name}: {len(snippets)} snippets, {time.time() - t0:.0f}s, rc={run.returncode}", file=sys.stderr)
    line = next((l for l in run.stdout.splitlines() if l.startswith("__RESULTS__")), None)
    if run.returncode == 0 and line is not None:
        return json.loads(line[len("__RESULTS__"):]), set()
    bad = set()
    for m in ERROR_LINE.finditer(run.stdout + run.stderr):
        n = int(m.group(1))
        bad |= {k for a, b, k in spans if a <= n <= b}
    return None, bad


def available() -> bool:
    return shutil.which("dotnet") is not None


def run_all(snippets: dict) -> dict[str, str]:
    """snippets: key -> code or (code, stdin text). Returns key -> normalized stdout, or 'COMPILE_ERROR' for snippets that do not compile."""
    if not snippets:
        return {}
    work = Path(tempfile.mkdtemp(prefix="cs_"))
    out: dict[str, str] = {}
    for g, group in enumerate(_groups(snippets)):
        out.update(_run_group(group, work / f"p{g}"))
    shutil.rmtree(work, ignore_errors=True)
    return {k: normalize(v) if v != "COMPILE_ERROR" else v for k, v in out.items()}


def _run_group(snippets: dict, work: Path) -> dict[str, str]:
    """Build; drop the snippets the compiler points at; build again (a few rounds at most)."""
    todo, failed = dict(snippets), {}
    for attempt in range(6):
        if not todo:
            break
        res, bad = _build_and_run(todo, work / f"try{attempt}")
        if res is not None:
            missing = {k: v for k, v in todo.items() if k not in res}
            if missing:  # stopped after a timeout: run the rest in a new process
                res.update(_run_group(missing, work / f"rest{attempt}"))
            return {**res, **failed}
        if not bad:
            if attempt == 0 and _build_and_run({"probe": 'Console.Write("ok");'}, work / "probe")[0] is None:
                raise RuntimeError("dotnet cannot build even an empty program (check the SDK installation)")
            bad = set(todo) if len(todo) == 1 else set()
            if not bad:  # error outside any snippet (e.g. clashing shared class): split in two
                keys = list(todo)
                half = len(keys) // 2
                left = _run_group({k: todo[k] for k in keys[:half]}, work / f"L{attempt}")
                right = _run_group({k: todo[k] for k in keys[half:]}, work / f"R{attempt}")
                return {**left, **right, **failed}
        for k in bad:
            failed[k] = "COMPILE_ERROR"
            todo.pop(k)
    return {**{k: "COMPILE_ERROR" for k in todo}, **failed}
