#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_phrase_search", os.path.join(HERE, "offline_phrase_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_phrase_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "# Guide\nThe quick brown fox jumps.\nQuick   brown   FOX runs quick brown.\n", "b.md": "quick brown fox\nquick brown\nbrown quick\n"}
try:
    rows = tool.build_index(FILES, "quick brown")
    check("count", len(rows) == 5, rows)
    check("first", rows[0] == {"file": "a.md", "line": 2, "column": 5, "text": "The quick brown fox jumps."}, rows)
    check("columns", [(r["file"], r["line"], r["column"]) for r in rows] == [("a.md",2,5),("a.md",3,1),("a.md",3,26),("b.md",1,1),("b.md",2,1)], rows)
    check("three-token", [(r["file"],r["line"],r["column"]) for r in tool.build_index(FILES, "quick brown fox")] == [("a.md",2,5),("a.md",3,1),("b.md",1,1)], tool.build_index(FILES, "quick brown fox"))
    check("mid-phrase", [(r["file"],r["line"],r["column"]) for r in tool.build_index(FILES, "brown fox jumps")] == [("a.md",2,11)], tool.build_index(FILES, "brown fox jumps"))
    check("single-word", len(tool.build_index(FILES, "fox")) == 3, tool.build_index(FILES, "fox"))
    check("case-insensitive", len(tool.build_index(FILES, "QUICK Brown")) == 5)
    check("empty-phrase", tool.build_index(FILES, "") == [] and tool.build_index(FILES, "   ") == [] and tool.build_index(FILES, "!!!") == [])
    check("missing", tool.build_index(FILES, "red fox") == [])
    check("not-consecutive", tool.search_text("quick red brown", "a.md", "quick brown") == [])
    check("punctuation-spacing", [r["column"] for r in tool.search_text("A quick,   brown fox!", "a.md", "quick brown")] == [3], tool.search_text("A quick,   brown fox!", "a.md", "quick brown"))
    check("apostrophe", [r["column"] for r in tool.search_text("don't stop now", "a.md", "don't stop")] == [1])
    check("sorted", [(r["file"],r["line"],r["column"]) for r in rows] == sorted((r["file"],r["line"],r["column"]) for r in rows))
    check("format", tool.format_row(rows[0]) == "a.md:2:5 The quick brown fox jumps.", tool.format_row(rows[0]))
    rep = tool.build_json_report(rows, "Quick Brown", 2)
    check("json-fields", rep["tool"] == "offline-phrase-search" and rep["phrase"] == "quick brown" and rep["match_count"] == 5 and rep["valid"] is True, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file","line","column","text"], parsed[:1])
    check("csv-first", parsed[1] == ["a.md","2","5","The quick brown fox jumps."], parsed)
    check("csv-count", len(parsed) == 6, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file","line","column","text"]])
    check("app-exists", os.path.isfile(os.path.join(HERE, "app", "index.html")))
    app_html = open(os.path.join(HERE, "app", "index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "app", "index.html")) else ""
    check("app-no-network-refs", "http://" not in app_html and "https://" not in app_html and "fetch(" not in app_html and "XMLHttpRequest" not in app_html, app_html[:200])
    check("app-hooks", 'id="input"' in app_html and 'id="phrase"' in app_html and 'id="run"' in app_html and 'id="out"' in app_html and "hiveAppRun" in app_html)
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="ops-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("quick brown in ignored suffix")
        p1 = run(["--root", tmp, "--phrase", "quick brown"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:2:5" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--phrase", "red fox"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--phrase", "Quick Brown", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 3 and parsed3.get("phrase") == "quick brown", (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--phrase", "quick brown", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
