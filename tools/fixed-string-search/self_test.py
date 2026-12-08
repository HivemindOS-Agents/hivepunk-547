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
FILES = {"a.md": "banana\nCat cat CAT\na.b aXb\n", "b.txt": "no hit here\nana again\n"}
try:
    rows = tool.build_index(FILES, "ana")
    # 'ana' in 'banana' at cols 2,4; in 'ana again' only at col 1
    # ('again' at col 5 is a-g-a-i-n, not 'ana'): total 3, not 4.
    check("overlap-count", len(rows) == 3, rows)
    check("overlap-positions", [(r["file"],r["line"],r["column"]) for r in rows] == [("a.md",1,2),("a.md",1,4),("b.txt",2,1)], rows)
    check("sorted", [(r["file"],r["line"],r["column"]) for r in rows] == sorted((r["file"],r["line"],r["column"]) for r in rows))
    check("case-sensitive-default", [r["column"] for r in tool.search_text(FILES["a.md"], "a.md", "cat")] == [5], tool.search_text(FILES["a.md"], "a.md", "cat"))
    check("ignore-case", [r["column"] for r in tool.search_text(FILES["a.md"], "a.md", "cat", True)] == [1,5,9], tool.search_text(FILES["a.md"], "a.md", "cat", True))
    check("literal-dot", [r["column"] for r in tool.search_text("a.b aXb", "a.md", "a.b")] == [1])
    check("literal-star", [r["column"] for r in tool.search_text("a*b axb", "a.md", "a*b")] == [1])
    check("empty-phrase", tool.build_index(FILES, "") == [])
    check("missing", tool.build_index(FILES, "zebra") == [])
    check("cross-line-no-match", tool.search_text("qui\nck", "a.md", "quick") == [])
    check("format", tool.format_row({"file":"a.md","line":2,"column":5,"text":"hi"}) == "a.md:2:5 hi")
    rep = tool.build_json_report(rows, "ana", 2, False)
    check("json-fields", rep["tool"] == "fixed-string-search" and rep["phrase"] == "ana" and rep["ignore_case"] is False and rep["valid"] is True and rep["match_count"] == len(rows), rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file","line","column","text"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file","line","column","text"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--phrase", "--json", "--csv", "--ignore-case"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 fixed_string_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="fss-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("ana in ignored suffix")
        p1 = run(["--root", tmp, "--phrase", "ana"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:1:2" in p1.stdout and "doc.md:1:4" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--phrase", "zebra"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--phrase", "cat", "--ignore-case", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 3 and parsed3.get("phrase") == "cat" and parsed3.get("ignore_case") is True, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--phrase", "ana", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text", (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
