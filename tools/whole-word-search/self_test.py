#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("whole_word_search", os.path.join(HERE, "whole_word_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "whole_word_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "cat sat\nthe cat sat\ncats scat\ncat\nmy_cat here\ncat,dog\nCAT here\n", "b.txt": "a cat.\ncatcat\n(cat)\n"}
try:
    rows = tool.build_index(FILES, "cat")
    check("word-count", len(rows) == 6, rows)
    check("word-positions", [(r["file"], r["line"], r["column"]) for r in rows] == [("a.md", 1, 1), ("a.md", 2, 5), ("a.md", 4, 1), ("a.md", 6, 1), ("b.txt", 1, 3), ("b.txt", 3, 2)], rows)
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    check("case-sensitive", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", "cat")] == [1, 2, 4, 6])
    check("ignore-case", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", "cat", True)] == [1, 2, 4, 6, 7])
    check("inside-word-no-match", tool.search_text("cats scat my_cat catcat cat1 1cat", "a.md", "cat") == [])
    # '(cat) cat. cat,dog': '(' is column 1, so matches start at columns 2, 7, 12.
    check("punctuation-boundaries", [r["column"] for r in tool.search_text("(cat) cat. cat,dog", "a.md", "cat")] == [2, 7, 12])
    check("multi-per-line", len(tool.search_text("cat and cat", "a.md", "cat")) == 2)
    check("indented-stripped", [r["text"] for r in tool.search_text("   a cat  ", "a.md", "cat")] == ["a cat"])
    check("literal-dot", [r["line"] for r in tool.search_text("a.c here\naXc here", "a.md", "a.c")] == [1])
    check("empty-word", tool.build_index(FILES, "") == [])
    check("missing", tool.build_index(FILES, "zebra") == [])
    check("word-longer-than-line", tool.search_text("ca", "a.md", "cat") == [])
    check("whole-line-word", [r["line"] for r in tool.search_text("cat", "a.md", "cat")] == [1])
    check("format", tool.format_row({"file": "a.md", "line": 2, "column": 5, "text": "hi"}) == "a.md:2:5 hi")
    rep = tool.build_json_report(rows, "cat", 2, False)
    check("json-fields", rep["tool"] == "whole-word-search" and rep["word"] == "cat" and rep["ignore_case"] is False and rep["valid"] is True and rep["match_count"] == 6, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "text"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["a.md", "1", "1", "cat sat"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--word", "--json", "--csv", "--ignore-case"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 whole_word_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="wws-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("cat in ignored whole word")
        p1 = run(["--root", tmp, "--word", "cat"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:1:1" in p1.stdout and "doc.md:2:5" in p1.stdout and "doc.md:3:" not in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--word", "zebra"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--word", "cat", "--ignore-case", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 5 and parsed3.get("word") == "cat" and parsed3.get("ignore_case") is True, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--word", "cat", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md,1,1,cat sat" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
