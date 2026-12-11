#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fixed_phrase_search", os.path.join(HERE, "fixed_phrase_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "fixed_phrase_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
TEXT = "The Quick Brown fox\nquick red brown\nbrown quick reversed\nquick  brown double space\na quick brown, again quick brown\n"
try:
    rows = tool.search_text(TEXT, "quick brown", "a.txt")
    check("multiword-phrase", [(r["line"], r["column"]) for r in rows] == [(1, 5), (5, 3), (5, 26)], rows)
    check("multiword-not-split", tool.search_text("quick red brown\n", "quick brown", "a.txt") == [] and tool.search_text("brown quick\n", "quick brown", "a.txt") == [])
    check("find-columns", tool.find_in_line("x Panch pan panch", "pan") == [3, 9, 13], tool.find_in_line("x Panch pan panch", "pan"))
    check("case-insensitive", len(tool.search_text("QUICK BROWN\n", "quick brown")) == 1)
    check("case-sensitive", tool.search_text("QUICK BROWN\n", "quick brown", case_sensitive=True) == [] and len(tool.search_text("quick brown\n", "quick brown", case_sensitive=True)) == 1)
    check("literal-regex-chars", tool.search_text("a+b*c.d\naaabbbbcdd\n", "a+b*c.d") == [{"file": "", "line": 1, "column": 1, "text": "a+b*c.d"}], tool.search_text("a+b*c.d\naaabbbbcdd\n", "a+b*c.d"))
    check("literal-punct-phrase", len(tool.search_text("say hello, world! ok\nhello,world\n", "hello, world")) == 1)
    check("empty-phrase", tool.search_text(TEXT, "") == [] and tool.find_in_line("abc", "") == [])
    check("no-match", tool.search_text(TEXT, "missing phrase") == [])
    check("search-files-sorted", [(r["file"], r["line"]) for r in tool.search_files({"b.txt": "quick brown\n", "a.txt": "x\nquick brown quick brown\n"}, "quick brown")] == [("a.txt", 2), (a if False else "a.txt", 2), ("b.txt", 1)] if False else [(r["file"], r["line"], r["column"]) for r in tool.search_files({"b.txt": "quick brown\n", "a.txt": "x\nquick brown quick brown\n"}, "quick brown")] == [("a.txt", 2, 1), ("a.txt", 2, 13), ("b.txt", 1, 1)], tool.search_files({"b.txt": "quick brown\n", "a.txt": "x\nquick brown quick brown\n"}, "quick brown"))
    check("format", tool.format_row(rows[0]) == "a.txt:1:5 The Quick Brown fox")
    rep = tool.build_json_report(rows, 1, "quick brown")
    check("json-fields", rep["tool"] == "mt-other-fixed-phrase-search" and rep["valid"] is True and rep["match_count"] == 3 and rep["phrase"] == "quick brown", rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    check("json-empty-valid", tool.build_json_report([], 0, "x")["valid"] is False)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv", parsed[0] == ["file", "line", "column", "text"] and parsed[1] == ["a.txt", "1", "5", "The Quick Brown fox"] and len(parsed) == 4, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--phrase", "--case-sensitive", "--json", "--csv"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 fixed_phrase_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:300]))
    tmp = tempfile.mkdtemp(prefix="fps-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.txt"), "w", encoding="utf-8").write(TEXT)
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("quick brown\n")
        p1 = run(["--root", tmp, "--phrase", "quick brown"])
        check("cli-multiword", p1.returncode == 0 and "doc.txt:1:5 The Quick Brown fox" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--phrase", "quick brown", "--json"])
        parsed2 = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json", p2.returncode == 0 and parsed2.get("match_count") == 3 and parsed2.get("file_count") == 1, (p2.returncode, p2.stdout[:300]))
        p3 = run(["--root", tmp, "--phrase", "quick brown", "--csv"])
        check("cli-csv", p3.returncode == 0 and p3.stdout.splitlines()[0] == "file,line,column,text", (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--phrase", "quick brown", "--case-sensitive"])
        check("cli-case-sensitive", p4.returncode == 0 and "doc.txt:1:" not in p4.stdout and "doc.txt:5:3" in p4.stdout, (p4.returncode, p4.stdout))
        p5 = run(["--root", tmp, "--phrase", "no such phrase"])
        check("cli-exit-1-none", p5.returncode == 1 and p5.stdout.strip() == "No matches.", (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
