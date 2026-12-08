#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_link_search", os.path.join(HERE, "offline_link_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_link_search.py")
results = []

def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))

def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)

FILES = {"a.md": "# Guide\nSee [docs](https://example.com/guide) and https://example.com/help\nEmpty [x]()\n![img](./pic.png)\nAnchor [up](#top) mail [m](mailto:a@b.com)\n", "b.md": "Relative [r](other.md)\nBroken [bad](http://)\n"}

try:
    rows = tool.build_index(FILES)
    check("count", len(rows) == 8, rows)
    check("sorted", [(r["file"], r["line"], r["url"]) for r in rows] == sorted((r["file"], r["line"], r["url"]) for r in rows))
    check("first", rows[0] == {"file": "a.md", "line": 2, "kind": "link", "text": "docs", "url": "https://example.com/guide", "category": "external", "valid": True}, rows[0])
    check("bare", any(r["kind"] == "bare" and r["url"] == "https://example.com/help" for r in rows), rows)
    check("no-double-count", len([r for r in rows if r["url"] == "https://example.com/guide"]) == 1, rows)
    check("image", any(r["kind"] == "image" and r["category"] == "relative" for r in rows), rows)
    check("categories", {r["category"] for r in rows} == {"external", "empty", "relative", "anchor", "email"}, rows)
    check("empty-invalid", [r for r in rows if r["category"] == "empty"][0]["valid"] is False)
    check("hostless-invalid", [r for r in rows if r["url"] == "http://"][0]["valid"] is False)
    check("query", len(tool.search_rows(rows, "EXAMPLE")) == 2, tool.search_rows(rows, "EXAMPLE"))
    check("query-missing", tool.search_rows(rows, "zzz") == [])
    check("format", tool.format_row(rows[0]) == "a.md:2 link https://example.com/guide category=external valid=true", tool.format_row(rows[0]))
    rep = tool.build_json_report(rows, "", 2)
    check("json-fields", rep["tool"] == "offline-link-search" and rep["link_count"] == 8 and rep["valid"] is False, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "kind", "text", "url", "category", "valid"], parsed[:1])
    check("csv-first-row", parsed[1] == ["a.md", "2", "link", "docs", "https://example.com/guide", "external", "true"], parsed)
    check("csv-rows-count", len(parsed) == 9, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "kind", "text", "url", "category", "valid"]])
    check("app-exists", os.path.isfile(os.path.join(HERE, "app", "index.html")))
    app_html = open(os.path.join(HERE, "app", "index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "app", "index.html")) else ""
    check("app-no-network-refs", "http://" not in app_html and "https://" not in app_html and "fetch(" not in app_html and "XMLHttpRequest" not in app_html, app_html[:200])
    check("app-hooks", 'id="input"' in app_html and 'id="run"' in app_html and 'id="out"' in app_html and "hiveAppRun" in app_html)
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="ols-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("[x](https://example.com/ignored)")
        p1 = run(["--root", tmp])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:2" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--query", "zzzabsent"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No links.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--query", "example", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("link_count") == 2, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,kind,text,url,category,valid" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
