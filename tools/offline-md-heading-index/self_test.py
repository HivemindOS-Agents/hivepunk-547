#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_md_heading_index", os.path.join(HERE, "offline_md_heading_index.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_md_heading_index.py")
results = []

def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))

def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)

FILES = {"a.md": "# Title One\nintro\n## Sub Section!\n### Deep\n", "b.md": "# Title One\n## Other\n```\n# Not Heading\n```\n"}

try:
    check("slugify", tool.slugify("Sub Section!") == "sub-section" and tool.slugify("!!!") == "section")
    rows = tool.build_index(FILES)
    check("count", len(rows) == 5, rows)
    check("sorted", [(r["file"], r["line"]) for r in rows] == sorted((r["file"], r["line"]) for r in rows))
    check("levels", [r["level"] for r in rows] == [1, 2, 3, 1, 2], rows)
    check("fence-ignored", all(r["text"] != "Not Heading" for r in rows))
    check("filter", [r["text"] for r in tool.filter_rows(rows, "sub")] == ["Sub Section!"])
    check("filter-slug", [r["text"] for r in tool.filter_rows(rows, "deep")] == ["Deep"])
    check("filter-empty", tool.filter_rows(rows, "") == rows)
    rep = tool.build_json_report(rows, "", 2)
    check("json-fields", rep["tool"] == "offline-md-heading-index" and rep["heading_count"] == 5 and rep["file_count"] == 2 and rep["level_counts"] == {"1": 2, "2": 2, "3": 1}, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    check("json-nomatch", tool.build_json_report([], "zzz", 2)["valid"] is False)
    csv_text = tool.build_csv_report(rows)
    parsed = list(csv.reader(io.StringIO(csv_text)))
    check("csv-header", parsed[0] == ["file", "level", "text", "slug", "line"], parsed[:1])
    check("csv-first-row", parsed[1] == ["a.md", "1", "Title One", "title-one", "1"], parsed)
    check("csv-rows-count", len(parsed) == 6, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "level", "text", "slug", "line"]])
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="hm-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        p1 = run(["--root", tmp])
        check("cli-exit-0", p1.returncode == 0 and "Title One" in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--query", "zzzabsent"])
        check("cli-exit-1-none", p2.returncode == 1, (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--query", "sub", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("heading_count") == 1, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,level,text,slug,line" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
