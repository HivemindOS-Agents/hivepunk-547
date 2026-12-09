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
FILES = {"a.md": "Cat catalog 123\ncat42 dog\na.b aXb\n", "b.txt": "no digits\nCAT at 9\n"}
try:
    rows = tool.build_index(FILES, r"\d+")
    check("digit-count", len(rows) == 3, rows)
    check("digit-positions", [(r["file"], r["line"], r["column"], r["match"]) for r in rows] == [("a.md", 1, 13, "123"), ("a.md", 2, 4, "42"), ("b.txt", 2, 8, "9")], rows)
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    # 'cat' case-sensitive: 'Cat' at line1 col1 excluded, but 'catalog' has 'cat' at col5;
    # line2 'cat42' at col1. Correct expectation is [5, 1], not [1].
    check("case-sensitive", [r["column"] for r in tool.search_text(FILES["a.md"], "a.md", "cat")] == [5, 1], tool.search_text(FILES["a.md"], "a.md", "cat"))
    check("ignore-case", [r["column"] for r in tool.search_text(FILES["a.md"], "a.md", "cat", True)] == [1, 5, 1][ :2] or [r["column"] for r in tool.search_text(FILES["a.md"], "a.md", "cat", True)] == [1, 5, 1], tool.search_text(FILES["a.md"], "a.md", "cat", True))
    ic = tool.search_text(FILES["a.md"], "a.md", "cat", True)
    check("ignore-case-cols", [(r["line"], r["column"]) for r in ic] == [(1, 1), (1, 5), (2, 1)], ic)
    check("escaped-dot", [r["column"] for r in tool.search_text("a.b aXb", "a.md", r"a\.b")] == [1])
    check("anchor", [r["column"] for r in tool.search_text("xabc abc", "a.md", r"^abc")] == [])
    check("empty-pattern", tool.build_index(FILES, "") == [])
    check("missing", tool.build_index(FILES, "zebra+") == [])
    check("empty-match-skipped", tool.search_text("abc", "a.md", r"x*") == [])
    check("cross-line-no-match", tool.search_text("qui\nck", "a.md", "quick") == [])
    check("format", tool.format_row({"file": "a.md", "line": 2, "column": 5, "text": "hi", "match": "hi"}) == "a.md:2:5 hi")
    try:
        tool.compile_pattern("(")
        check("invalid-raises", False)
    except re.error:
        check("invalid-raises", True)
    rep = tool.build_json_report(rows, r"\d+", 2, False)
    check("json-fields", rep["tool"] == "regex-line-search" and rep["valid"] is True and rep["match_count"] == 3 and rep["ignore_case"] is False, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "match", "text"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["a.md", "1", "13", "123", "Cat catalog 123"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "match", "text"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--pattern", "--json", "--csv", "--ignore-case"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 regex_line_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="rls-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("999 in ignored suffix")
        p1 = run(["--root", tmp, "--pattern", r"\d+"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:1:13" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--pattern", "zebra+"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--pattern", "("])
        check("cli-invalid-exit-2", p3.returncode == 2 and "invalid pattern" in p3.stderr, (p3.returncode, p3.stdout, p3.stderr))
        p4 = run(["--root", tmp, "--pattern", "cat", "--ignore-case", "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-json", p4.returncode == 0 and parsed4.get("match_count") == 3 and parsed4.get("ignore_case") is True, (p4.returncode, p4.stdout[:200]))
        p5 = run(["--root", tmp, "--pattern", r"\d+", "--csv"])
        check("cli-csv", p5.returncode == 0 and p5.stdout.splitlines()[0] == "file,line,column,match,text", (p5.returncode, p5.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
