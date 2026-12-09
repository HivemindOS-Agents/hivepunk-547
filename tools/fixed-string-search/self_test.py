#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fixed_string_search", os.path.join(HERE, "fixed_string_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "fixed_string_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "banana\ncat sat\nCathedral dog\n  indented phrase here\ncat cat\n", "b.txt": "ana again\nnope\n"}
try:
    rows = tool.build_index(FILES, "cat")
    check("overlap-count", [(r["line"], r["column"]) for r in tool.search_text("banana\n", "a.md", "ana")] == [(1, 2), (1, 4)], tool.search_text("banana\n", "a.md", "ana"))
    check("overlap-aaaa", [r["column"] for r in tool.search_text("aaaa\n", "a.md", "aa")] == [1, 2, 3])
    check("overlap-find", tool.find_overlapping("banana", "ana") == [1, 3] and tool.count_overlapping("aaaa", "aa") == 3)
    check("overlap-multi-lines", [(r["line"], r["column"]) for r in tool.search_text("banana\nana\n", "a.md", "ana")] == [(1, 2), (1, 4), (2, 1)])
    check("non-overlap-normal", [r["column"] for r in tool.search_text("cat cat\n", "a.md", "cat")] == [1, 5])
    check("phrase-count", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", "cat")] == [2, 5, 5], rows)
    check("case-sensitive", len(rows) == 3 and all(r["file"] == "a.md" for r in rows), rows)
    check("ignore-case", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", "cat", ignore_case=True)] == [2, 3, 5, 5])
    check("ignore-case-overlap", [r["column"] for r in tool.search_text("Banana\n", "a.md", "ANA", ignore_case=True)] == [2, 4])
    check("column", tool.search_text(FILES["a.md"], "a.md", "sat") == [{"file": "a.md", "line": 2, "column": 5, "text": "cat sat"}])
    check("indented-stripped", tool.search_text("   cat sat  \t\n", "a.md", "cat") == [{"file": "a.md", "line": 1, "column": 1, "text": "cat sat"}])
    check("multiword-phrase", tool.build_index(FILES, "indented phrase") == [{"file": "a.md", "line": 4, "column": 1, "text": "indented phrase here"}] and tool.build_index(FILES, "phrase") == [{"file": "a.md", "line": 4, "column": 10, "text": "indented phrase here"}], (tool.build_index(FILES, "indented phrase"), tool.build_index(FILES, "phrase")))
    check("empty-phrase", tool.build_index(FILES, "") == [] and tool.build_index(FILES, None) == [] and tool.search_text("banana", "a.md", "") == [])
    check("missing-phrase", tool.build_index(FILES, "zzz") == [])
    check("literal-not-regex", [r["line"] for r in tool.search_text("c.t literal\ncat\n", "a.md", "c.t")] == [1])
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    check("format", tool.format_row({"file": "a.md", "line": 1, "column": 2, "text": "banana"}) == "a.md:1:2 banana")
    rep = tool.build_json_report(rows, "cat", 2, False)
    check("json-fields", rep["tool"] == "fixed-string-search" and rep["phrase"] == "cat" and rep["needle"] == "cat" and rep["ignore_case"] is False and rep["valid"] is True and rep["match_count"] == 3 and rep["file_count"] == 2, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "text"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["a.md", "2", "1", "cat sat"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--phrase", "--ignore-case", "--json", "--csv"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 fixed_string_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="fss-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write("banana\ncat sat\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("ana ana ana")
        p1 = run(["--root", tmp, "--phrase", "ana"])
        check("cli-overlap-exit-0", p1.returncode == 0 and "doc.md:1:2 banana" in p1.stdout and "doc.md:1:4 banana" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--phrase", "zzz"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--phrase", "ana", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 2 and parsed3.get("phrase") == "ana", (p3.returncode, p3.stdout[:300]))
        p4 = run(["--root", tmp, "--phrase", "ana", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md,1,2,banana" in p4.stdout and "doc.md,1,4,banana" in p4.stdout, (p4.returncode, p4.stdout[:300]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
