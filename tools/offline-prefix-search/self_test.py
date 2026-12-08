#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_prefix_search", os.path.join(HERE, "offline_prefix_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_prefix_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "# Guide\nThe catalog catalogues cat.\nCats catalogue categorise.\n", "b.md": "a category of cats\ndogs catalogue cat\n"}
try:
    rows = tool.build_index(FILES, "cat")
    check("count", len(rows) == 10, rows)
    check("first", rows[0] == {"file": "a.md", "line": 2, "column": 5, "text": "The catalog catalogues cat."}, rows)
    check("columns", [(r["file"], r["line"], r["column"]) for r in rows] == [("a.md",2,5),("a.md",2,14),("a.md",2,25),("a.md",3,1),("a.md",3,6),("a.md",3,16),("b.md",1,3),("b.md",1,15),("b.md",2,6),("b.md",2,16)], rows)
    check("narrower-catalog", len(tool.build_index(FILES, "catalog")) == 4, tool.build_index(FILES, "catalog"))
    check("narrower-cata", len(tool.build_index(FILES, "cata")) == 6, tool.build_index(FILES, "cata"))
    check("exact-width", len(tool.build_index(FILES, "cats")) == 2, tool.build_index(FILES, "cats"))
    check("dog-prefix", [(r["file"],r["line"],r["column"]) for r in tool.build_index(FILES, "dog")] == [("b.md",2,1)], tool.build_index(FILES, "dog"))
    check("case-insensitive", len(tool.build_index(FILES, "CAT")) == 10 and len(tool.build_index(FILES, "Catalog")) == 4)
    check("empty-prefix", tool.build_index(FILES, "") == [] and tool.build_index(FILES, "   ") == [])
    check("missing", tool.build_index(FILES, "zebra") == [])
    check("apostrophe-prefix", [r["column"] for r in tool.search_text("don't stop", "a.md", "don")] == [1])
    check("sorted", [(r["file"],r["line"],r["column"]) for r in rows] == sorted((r["file"],r["line"],r["column"]) for r in rows))
    check("format", tool.format_row(rows[0]) == "a.md:2:5 The catalog catalogues cat.", tool.format_row(rows[0]))
    rep = tool.build_json_report(rows, "Cat", 2)
    check("json-fields", rep["tool"] == "offline-prefix-search" and rep["prefix"] == "cat" and rep["match_count"] == 10 and rep["valid"] is True, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file","line","column","text"], parsed[:1])
    check("csv-first", parsed[1] == ["a.md","2","5","The catalog catalogues cat."], parsed)
    check("csv-count", len(parsed) == 11, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file","line","column","text"]])
    check("app-exists", os.path.isfile(os.path.join(HERE, "app", "index.html")))
    app_html = open(os.path.join(HERE, "app", "index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "app", "index.html")) else ""
    check("app-no-network-refs", "http://" not in app_html and "https://" not in app_html and "fetch(" not in app_html and "XMLHttpRequest" not in app_html, app_html[:200])
    check("app-hooks", 'id="input"' in app_html and 'id="prefix"' in app_html and 'id="run"' in app_html and 'id="out"' in app_html and "hiveAppRun" in app_html)
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="ops-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("catalog in ignored suffix")
        p1 = run(["--root", tmp, "--prefix", "cat"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:2:5" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--prefix", "zebra"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--prefix", "Catalog", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 3 and parsed3.get("prefix") == "catalog", (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--prefix", "cat", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
