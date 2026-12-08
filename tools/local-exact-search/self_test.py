#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("local_exact_search", os.path.join(HERE, "local_exact_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "local_exact_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "# Guide\nThe cat sat.\nCats catalog cat Cat\n", "b.md": "a cat and a dog\ncatalog cat\n"}
try:
    rows = tool.build_index(FILES, "cat")
    check("count", len(rows) == 5, rows)
    check("positions", [(r["file"], r["line"], r["column"]) for r in rows] == [("a.md",2,5),("a.md",3,14),("a.md",3,18),("b.md",1,3),("b.md",2,9)], rows)
    check("not-cats", len(tool.build_index(FILES, "cats")) == 1, tool.build_index(FILES, "cats"))
    check("not-catalog", len(tool.build_index(FILES, "catalog")) == 2, tool.build_index(FILES, "catalog"))
    check("case-insensitive", len(tool.build_index(FILES, "CAT")) == 5 and len(tool.build_index(FILES, "Cat")) == 5)
    check("exact-only", tool.search_text("cathedral catalogue category", "a.md", "cat") == [])
    check("empty-word", tool.build_index(FILES, "") == [] and tool.build_index(FILES, "   ") == [])
    check("multi-word-word", tool.build_index(FILES, "cat dog") == [])
    check("missing", tool.build_index(FILES, "zebra") == [])
    check("apostrophe-token", [r["column"] for r in tool.search_text("don't stop", "a.md", "don't")] == [1] and tool.search_text("don't stop", "a.md", "don") == [])
    check("sorted", [(r["file"],r["line"],r["column"]) for r in rows] == sorted((r["file"],r["line"],r["column"]) for r in rows))
    check("format", tool.format_row(rows[0]) == "a.md:2:5 The cat sat.", tool.format_row(rows[0]))
    rep = tool.build_json_report(rows, " Cat ", 2)
    check("json-fields", rep["tool"] == "local-exact-search" and rep["word"] == "cat" and rep["match_count"] == 5 and rep["valid"] is True, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file","line","column","text"], parsed[:1])
    check("csv-first", parsed[1] == ["a.md","2","5","The cat sat."], parsed)
    check("csv-count", len(parsed) == 6, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file","line","column","text"]])
    check("app-exists", os.path.isfile(os.path.join(HERE, "app", "index.html")))
    app_html = open(os.path.join(HERE, "app", "index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "app", "index.html")) else ""
    check("app-no-network-refs", "http://" not in app_html and "https://" not in app_html and "fetch(" not in app_html and "XMLHttpRequest" not in app_html, app_html[:200])
    check("app-hooks", 'id="input"' in app_html and 'id="word"' in app_html and 'id="run"' in app_html and 'id="out"' in app_html and "hiveAppRun" in app_html)
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="les-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("cat in ignored suffix")
        p1 = run(["--root", tmp, "--word", "cat"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:2:5" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--word", "zebra"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--word", "Catalog", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 1 and parsed3.get("word") == "catalog", (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--word", "cat", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
