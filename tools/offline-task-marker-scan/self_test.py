#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_task_marker_scan", os.path.join(HERE, "offline_task_marker_scan.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_task_marker_scan.py")
results = []

def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))

def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)

FILES = {"a.md": "# Guide\nTODO add examples\nplain line\nFIXME: fix slug\n", "b.md": "todo lowercase ignored\nNOTE check this TODO and FIXME\nXXX old hack? HACK it\n"}

try:
    rows = tool.build_index(FILES)
    check("count", len(rows) == 6, rows)
    check("sorted", [(r["file"], r["line"]) for r in rows] == sorted((r["file"], r["line"]) for r in rows))
    check("first", rows[0] == {"file": "a.md", "line": 2, "marker": "TODO", "text": "TODO add examples"}, rows)
    check("case-sensitive", all(r["marker"] == "TODO" for r in rows if r["file"] == "b.md" and r["line"] == 1) == False)
    check("multi-per-line", len([r for r in rows if r["file"] == "b.md" and r["line"] == 2]) == 3, rows)
    check("word-boundary", tool.scan_text("TODOs TODOS TODO", "x.md") == [{"file": "x.md", "line": 1, "marker": "TODO", "text": "TODOs TODOS TODO"}])
    check("marker-filter", [r["marker"] for r in tool.filter_rows(rows, marker="TODO")] == ["TODO", "TODO"])
    check("query-filter", [r["file"] for r in tool.filter_rows(rows, query="slug")] == ["a.md"])
    check("empty", tool.build_index({"a.md": "nothing here"}) == [])
    rep = tool.build_json_report(rows, "", "", 2)
    check("json-fields", rep["tool"] == "offline-task-marker-scan" and rep["marker_count"] == 6 and rep["marker_counts"].get("TODO") == 3 and rep["valid"] is True, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "marker", "text"], parsed[:1])
    check("csv-first-row", parsed[1] == ["a.md", "2", "TODO", "TODO add examples"], parsed)
    check("csv-rows-count", len(parsed) == 7, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "marker", "text"]])
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="tm-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("TODO in ignored suffix")
        p1 = run(["--root", tmp])
        check("cli-exit-0", p1.returncode == 0 and "TODO" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--query", "zzzabsent"])
        check("cli-exit-1-none", p2.returncode == 1, (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--marker", "FIXME", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("marker_count") == 1, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,marker,text" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
