#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_search", os.path.join(HERE, "offline_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_search.py")
results = []

def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))

def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)

def names(hits):
    return [h["file"] for h in hits]

FILES = {
    "a.md": "offline search offline search guide",
    "b.md": "offline guide notes",
    "c.md": "unrelated cooking recipes",
}

try:
    check("tokenize", tool.tokenize("Offline, SEARCH! x9") == ["offline", "search", "x9"])
    idx = tool.build_index(FILES)
    check("index-counts", idx["offline"] == {"a.md": 2, "b.md": 1}, idx.get("offline"))
    hits = tool.search_files(FILES, "offline")
    check("ranked", names(hits) == ["a.md", "b.md"] and hits[0]["score"] == 2, hits)
    check("and-semantics", names(tool.search_files(FILES, "offline search")) == ["a.md"])
    check("prefix-match", names(tool.search_files(FILES, "offli sea")) == ["a.md"])
    check("prefix-score", tool.search_files(FILES, "offli")[0]["score"] == 2, tool.search_files(FILES, "offli"))
    check("exact-vs-prefix", names(tool.search_files(FILES, "guide")) == ["a.md", "b.md"])
    check("missing-term", tool.search_files(FILES, "absentterm") == [])
    check("empty-query", tool.search_files(FILES, "   ") == [])
    check("index-search-agrees", names(tool.search_index(idx, "offline")) == names(hits))
    rep = tool.build_json_report("offline", hits, len(FILES))
    check("json-fields", rep["tool"] == "offline-doc-search" and rep["result_count"] == 2 and rep["valid"] is True and rep["file_count"] == 3, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    empty_rep = tool.build_json_report("zzz", [], 3)
    check("json-nomatch", empty_rep["valid"] is False and empty_rep["result_count"] == 0 and json.loads(json.dumps(empty_rep)) == empty_rep)
    csv_text = tool.build_csv_report(hits)
    rows = list(csv.reader(io.StringIO(csv_text)))
    check("csv-header", rows[0] == ["file", "score", "terms"], rows[:1])
    check("csv-rows", rows[1:] == [["a.md", "2", "offline"], ["b.md", "1", "offline"]], rows)
    check("csv-empty-header-only", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "score", "terms"]])
    # CLI against a temp fixture written under HERE (cleaned up after)
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="ods-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        p1 = run(["--root", tmp, "--query", "offli"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md" in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--query", "zzzabsent"])
        check("cli-exit-1-none", p2.returncode == 1, (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--query", "offline", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed.get("result_count") == 1, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--query", "offline", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,score,terms" and "doc.md" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
