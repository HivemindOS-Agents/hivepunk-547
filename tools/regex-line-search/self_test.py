#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("regex_line_search", os.path.join(HERE, "regex_line_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "regex_line_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "cat123 sat\ndog only\nxx cat9\nCAT now\ncat sat\n", "b.txt": "zz cat42 here\ndog\n"}
try:
    rows = tool.build_index(FILES, r"cat\d+")
    check("regex-count", len(rows) == 3, rows)
    check("regex-positions", [(r["file"], r["line"], r["column"]) for r in rows] == [("a.md", 1, 1), ("a.md", 3, 4), ("b.txt", 1, 4)], rows)
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    check("case-sensitive", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", r"cat\d+")] == [1, 3])
    check("ignore-case", [r["line"] for r in tool.search_text("CAT9 now\nnone\nCat7", "a.md", r"cat\d+", True)] == [1, 3])
    check("anchor", [r["line"] for r in tool.search_text("cat sat\nx cat", "a.md", r"^cat")] == [1])
    check("column", tool.search_text("xx yy cat", "a.md", "cat")[0]["column"] == 7)
    check("indented-and-trailing-stripped", tool.search_text("   xx cat  \t\n", "a.md", "cat") == [{"file": "a.md", "line": 1, "column": 4, "text": "xx cat"}])
    check("empty-pattern", tool.build_index(FILES, "") == [])
    check("invalid-pattern", tool.build_index(FILES, "[") == [] and tool.compile_pattern("[") is None)
    check("missing", tool.build_index(FILES, r"zebra\d+") == [])
    check("blank-lines-no-match", tool.search_text("\n  \n", "a.md", "cat") == [])
    check("format", tool.format_row({"file": "a.md", "line": 1, "column": 4, "text": "xx cat"}) == "a.md:1:4 xx cat")
    rep = tool.build_json_report(rows, r"cat\d+", 2, False)
    check("json-fields", rep["tool"] == "regex-line-search" and rep["pattern"] == r"cat\d+" and rep["ignore_case"] is False and rep["valid"] is True and rep["match_count"] == 3, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "text"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["a.md", "1", "1", "cat123 sat"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--pattern", "--json", "--csv", "--ignore-case"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 regex_line_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="rls-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("cat99 in ignored suffix")
        p1 = run(["--root", tmp, "--pattern", r"cat\d+"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:1:1" in p1.stdout and "doc.md:3:4" in p1.stdout and "doc.md:2:" not in p1.stdout and "doc.md:4:" not in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--pattern", r"zebra\d+"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--pattern", r"cat\d+", "--ignore-case", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 3 and parsed3.get("pattern") == r"cat\d+" and parsed3.get("ignore_case") is True, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--pattern", r"cat\d+", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md,1,1,cat123 sat" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
