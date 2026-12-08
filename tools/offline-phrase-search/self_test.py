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

FILES = {
    "a.md": "The offline phrase search guide. Offline phrase search wins.",
    "b.md": "offline docs and phrase notes",
    "c.md": "cooking recipes only",
}

try:
    check("parse", tool.parse_query('"phrase search" offli') == (["phrase search"], ["offli"]))
    check("phrase-only", [r["file"] for r in tool.search_files(FILES, '"phrase search"')] == ["a.md"])
    check("phrase-and-term", [r["file"] for r in tool.search_files(FILES, '"phrase search" guide')] == ["a.md"])
    check("phrase-excludes-b", "b.md" not in [r["file"] for r in tool.search_files(FILES, '"phrase search"')])
    check("term-prefix", [r["file"] for r in tool.search_files(FILES, "offli")] == ["a.md", "b.md"])
    check("empty", tool.search_files(FILES, "") == [] and tool.search_files(FILES, '""') == [])
    check("missing", tool.search_files(FILES, '"zzz phrase"') == [])
    hits = tool.search_files(FILES, '"phrase search"')
    check("snippet", "phrase search" in hits[0]["snippet"].lower(), hits)
    check("snippet-bounds", tool.make_snippet("x" * 100 + "needle" + "y" * 100, ["needle"], []) .startswith("...") and "needle" in tool.make_snippet("x" * 100 + "needle" + "y" * 100, ["needle"], []))
    rep = tool.build_json_report('"phrase search"', hits, 3)
    check("json-fields", rep["tool"] == "offline-phrase-search" and rep["result_count"] == 1 and rep["phrases"] == ["phrase search"] and rep["valid"] is True, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    csv_text = tool.build_csv_report(hits)
    rows = list(csv.reader(io.StringIO(csv_text)))
    check("csv-header", rows[0] == ["file", "score", "phrases", "terms", "snippet"], rows[:1])
    check("csv-row", rows[1][0] == "a.md" and rows[1][2] == "phrase search", rows)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "score", "phrases", "terms", "snippet"]])
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="ops-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("phrase search in ignored suffix")
        p1 = run(["--root", tmp, "--query", '"phrase search"'])
        check("cli-exit-0", p1.returncode == 0 and "doc.md" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--query", '"zzz absent"'])
        check("cli-exit-1-none", p2.returncode == 1, (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--query", '"phrase search"', "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed.get("result_count") == 1, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--query", '"phrase search"', "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,score,phrases,terms,snippet" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
