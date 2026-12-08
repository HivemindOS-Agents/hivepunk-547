#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_text_search", os.path.join(HERE, "offline_text_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_text_search.py")
results = []

def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))

def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)

FILES = {"a.md": "# Guide\nOffline offline GUIDE\nplain line\n", "b.md": "search here\nAAA aa\n"}

try:
    rows = tool.build_index(FILES, "offline")
    check("count", len(rows) == 2, rows)
    check("first", rows[0] == {"file": "a.md", "line": 2, "column": 1, "text": "Offline offline GUIDE"}, rows)
    check("second-column", rows[1]["column"] == 9, rows)
    check("case-insensitive", len(tool.build_index(FILES, "GUIDE")) == 2, tool.build_index(FILES, "GUIDE"))
    check("empty-query", tool.build_index(FILES, "") == [])
    check("missing", tool.build_index(FILES, "zzz") == [])
    check("non-overlap", [r["column"] for r in tool.search_text("AAA aa", "b.md", "aa")] == [1, 5], tool.search_text("AAA aa", "b.md", "aa"))
    check("regex", [r["column"] for r in tool.build_index(FILES, r"col\d", regex=True)] == [] and len(tool.build_index({"x.md": "a123 b45"}, r"\d+", regex=True)) == 2, tool.build_index({"x.md": "a123 b45"}, r"\d+", regex=True))
    check("regex-case-sensitive", tool.build_index(FILES, "guide", regex=True) == [], tool.build_index(FILES, "guide", regex=True))
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    check("format", tool.format_row(rows[0]) == "a.md:2:1 Offline offline GUIDE", tool.format_row(rows[0]))
    rep = tool.build_json_report(rows, "offline", False, 2)
    check("json-fields", rep["tool"] == "offline-text-search" and rep["match_count"] == 2 and rep["valid"] is True and rep["regex"] is False, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "text"], parsed[:1])
    check("csv-first-row", parsed[1] == ["a.md", "2", "1", "Offline offline GUIDE"], parsed)
    check("csv-rows-count", len(parsed) == 3, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text"]])
    check("app-exists", os.path.isfile(os.path.join(HERE, "app", "index.html")))
    app_html = open(os.path.join(HERE, "app", "index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "app", "index.html")) else ""
    check("app-no-network-refs", "http://" not in app_html and "https://" not in app_html and "fetch(" not in app_html and "XMLHttpRequest" not in app_html, app_html[:200])
    check("app-hooks", 'id="input"' in app_html and 'id="query"' in app_html and 'id="run"' in app_html and 'id="out"' in app_html and "hiveAppRun" in app_html)
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="ots-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("offline in ignored suffix")
        p1 = run(["--root", tmp, "--query", "offline"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:2:1" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--query", "zzzabsent"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--query", "Offline|offline", "--regex", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json-regex", p3.returncode == 0 and parsed3.get("match_count") == 2 and parsed3.get("regex") is True, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--query", "offline", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
        p5 = run(["--root", tmp, "--query", "[unclosed", "--regex"])
        check("cli-bad-regex", p5.returncode == 2 and "invalid regex" in p5.stderr, (p5.returncode, p5.stdout, p5.stderr))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
