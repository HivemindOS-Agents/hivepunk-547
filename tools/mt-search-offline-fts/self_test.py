#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mt_search", os.path.join(HERE, "mt_search.py"))
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "mt_search.py")
results = []

def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))

def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30)

GOOD = {
    "a.md": "offline search offline search",
    "b.md": "offline guide",
    "c.md": "unrelated notes",
}

try:
    check("tokenize", tool.tokenize("Offline, SEARCH! x9") == ["offline", "search", "x9"], tool.tokenize("Offline, SEARCH! x9"))
    idx = tool.build_index(GOOD)
    check("index-counts", idx["offline"] == {"a.md": 2, "b.md": 1}, idx.get("offline"))
    # good case: single term, ranking by frequency
    hits = tool.search_files(GOOD, "offline")
    check("good-ranked", [h["file"] for h in hits] == ["a.md", "b.md"], hits)
    check("good-score", hits[0]["score"] == 2 and hits[1]["score"] == 1, hits)
    # AND semantics
    hits2 = tool.search_files(GOOD, "offline search")
    check("and-semantics", [h["file"] for h in hits2] == ["a.md"], hits2)
    # missing term / empty query
    check("missing-term", tool.search_files(GOOD, "absentterm") == [])
    check("empty-query", tool.search_files(GOOD, "   ") == [])
    # case-insensitive
    check("case-insensitive", [h["file"] for h in tool.search_files(GOOD, "OFFLINE")] == ["a.md", "b.md"])
    # fixture case
    fx_path = os.path.join(HERE, "data", "sample_docs.md")
    fx = open(fx_path, encoding="utf-8").read() if os.path.isfile(fx_path) else ""
    check("fixture-exists", "SYNTHETIC FIXTURE" in fx and "Untested" in fx and "Could not confirm" in fx, fx[:80])
    fhits = tool.search_files({"sample_docs.md": fx}, "offline")
    check("fixture-found", len(fhits) == 1 and fhits[0]["file"] == "sample_docs.md", fhits)
    check("fixture-and", tool.search_files({"sample_docs.md": fx}, "offline fixture") != [])
    check("fixture-missing", tool.search_files({"sample_docs.md": fx}, "zzzabsent") == [])
    # JSON round-trip
    rep = tool.build_json_report("offline", hits, len(GOOD))
    check("json-count", rep["result_count"] == 2 and rep["valid"] is True and rep["file_count"] == 3, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    rep0 = tool.build_json_report("absentterm", [], len(GOOD))
    check("json-empty-valid-false", rep0["valid"] is False and rep0["result_count"] == 0, rep0)
    # CLI over the fixture folder
    proc = run(["--root", "data", "--query", "offline"])
    check("cli-exit-0", proc.returncode == 0 and "sample_docs.md" in proc.stdout, (proc.returncode, proc.stdout, proc.stderr))
    proc_j = run(["--root", "data", "--query", "offline", "--json"])
    parsed = json.loads(proc_j.stdout) if proc_j.stdout.strip() else {}
    check("cli-json", proc_j.returncode == 0 and parsed.get("result_count", 0) >= 1, (proc_j.returncode, proc_j.stdout[:200]))
    proc_none = run(["--root", "data", "--query", "zzzabsent"])
    check("cli-exit-1-none", proc_none.returncode == 1, (proc_none.returncode, proc_none.stdout))
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
