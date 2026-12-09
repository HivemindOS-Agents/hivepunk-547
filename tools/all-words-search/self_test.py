#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("all_words_search", os.path.join(HERE, "all_words_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "all_words_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "cat sat\nsat cat\ncat only\n dog sat cat \nCAT sat\ncat a.c sat\n", "b.txt": "cat sat here\ndog\n"}
try:
    rows = tool.build_index(FILES, ["cat", "sat"])
    check("all-count", len(rows) == 5, rows)
    check("all-positions", [(r["file"], r["line"], r["column"]) for r in rows] == [("a.md", 1, 1), ("a.md", 2, 1), ("a.md", 4, 1), ("a.md", 6, 1), ("b.txt", 1, 1)], rows)
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    check("order-independent", [r["line"] for r in tool.search_text("sat then cat\ncat then sat", "a.md", ["cat", "sat"])] == [1, 2])
    check("missing-one-term", tool.search_text("cat only\nsat only\nnone", "a.md", ["cat", "sat"]) == [])
    check("case-sensitive", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", ["cat", "sat"])] == [1, 2, 4, 6])
    check("ignore-case", [r["line"] for r in tool.search_text("CAT SAT\ncat only\nSat Cat", "a.md", ["cat", "sat"], True)] == [1, 3])
    check("indented-and-trailing-stripped", tool.search_text("   cat sat  \t\n", "a.md", ["cat", "sat"]) == [{"file": "a.md", "line": 1, "column": 1, "text": "cat sat"}])
    check("literal-dot-term", [r["line"] for r in tool.search_text("cat a.c sat\ncat aXc sat\na.c cat", "a.md", ["cat", "a.c"])] == [1, 3])
    check("parse-terms", tool.parse_terms("cat, sat , dog") == ["cat", "sat", "dog"] and tool.parse_terms("") == [] and tool.parse_terms(" , ,") == [])
    check("empty-terms", tool.build_index(FILES, []) == [] and tool.build_index(FILES, [""]) == [])
    check("missing", tool.build_index(FILES, ["cat", "zebra"]) == [])
    check("single-term", [r["line"] for r in tool.search_text("cat sat\ndog", "a.md", ["sat"])] == [1])
    check("blank-lines-no-match", tool.search_text("\n  \n", "a.md", ["cat"]) == [])
    check("format", tool.format_row({"file": "a.md", "line": 1, "column": 1, "text": "cat sat"}) == "a.md:1:1 cat sat")
    rep = tool.build_json_report(rows, ["cat", "sat"], 2, False)
    check("json-fields", rep["tool"] == "all-words-search" and rep["terms"] == ["cat", "sat"] and rep["ignore_case"] is False and rep["valid"] is True and rep["match_count"] == 5, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "text"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["a.md", "1", "1", "cat sat"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--all", "--json", "--csv", "--ignore-case"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 all_words_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="aws-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("cat sat in ignored suffix")
        p1 = run(["--root", tmp, "--all", "cat,sat"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:1:1" in p1.stdout and "doc.md:2:1" in p1.stdout and "doc.md:4:1" in p1.stdout and "doc.md:3:" not in p1.stdout and "doc.md:5:" not in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--all", "cat,zebra"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--all", "cat,sat", "--ignore-case", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 5 and parsed3.get("terms") == ["cat", "sat"] and parsed3.get("ignore_case") is True, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--all", "cat,sat", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md,1,1,cat sat" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
