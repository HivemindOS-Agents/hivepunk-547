#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("line_length_search", os.path.join(HERE, "line_length_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "line_length_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "cat sat\nx\nlonger line here\n  indented line  \n\ndog\n", "b.txt": "hi\na longer txt line\n"}
try:
    rows = tool.build_index(FILES, 7, 0)
    check("min-count", len(rows) == 4, rows)
    check("min-positions", [(r["file"], r["line"]) for r in rows] == [("a.md", 1), ("a.md", 3), ("a.md", 4), ("b.txt", 2)], rows)
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    check("range-count", len(tool.build_index(FILES, 7, 13)) == 2 and [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", 7, 13)] == [1, 4])
    check("max-only", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", 0, 3)] == [2, 6])
    check("inclusive-bounds", [r["line"] for r in tool.search_text("ab\nabc\nabcd", "a.md", 3, 3)] == [2])
    check("no-bounds-nonempty", len(tool.build_index(FILES, 0, 0)) == 6)
    check("indented-stripped", tool.search_text("   cat sat  \t\n", "a.md", 7, 7) == [{"file": "a.md", "line": 1, "column": 1, "text": "cat sat"}])
    check("blank-excluded", tool.search_text("\n  \ncat\n", "a.md", 0, 0) == [{"file": "a.md", "line": 3, "column": 1, "text": "cat"}])
    check("inverted-range", tool.build_index(FILES, 10, 5) == [])
    check("too-long", tool.build_index(FILES, 100, 0) == [])
    check("format", tool.format_row({"file": "a.md", "line": 1, "column": 1, "text": "cat sat"}) == "a.md:1:1 cat sat")
    rep = tool.build_json_report(rows, 7, 0, 2)
    check("json-fields", rep["tool"] == "line-length-search" and rep["min_length"] == 7 and rep["max_length"] == 0 and rep["valid"] is True and rep["match_count"] == 4 and rep["file_count"] == 2, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "text"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["a.md", "1", "1", "cat sat"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--min-length", "--max-length", "--json", "--csv"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 line_length_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="lls-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("a very long log line that would match")
        p1 = run(["--root", tmp, "--min-length", "7", "--max-length", "13"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:1:1 cat sat" in p1.stdout and "doc.md:4:1 indented line" in p1.stdout and "doc.md:3:" not in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--min-length", "100"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--min-length", "7", "--max-length", "13", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 2 and parsed3.get("min_length") == 7 and parsed3.get("max_length") == 13, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--min-length", "7", "--max-length", "13", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md,1,1,cat sat" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
