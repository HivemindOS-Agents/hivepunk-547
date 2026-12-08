#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, socket, subprocess, sys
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
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)

def names(hits):
    return [h["file"] for h in hits]

GOOD = {
    "a.md": "offline search offline search",
    "b.md": "offline guide",
    "c.md": "unrelated notes",
}
PH = {
    "a.md": "offline search guide",
    "b.md": "search offline guide",
    "c.md": "offline x search",
}

try:
    # v1 behaviour kept
    check("tokenize", tool.tokenize("Offline, SEARCH! x9") == ["offline", "search", "x9"])
    idx = tool.build_index(GOOD)
    check("index-counts", idx["offline"] == {"a.md": 2, "b.md": 1}, idx.get("offline"))
    hits = tool.search_files(GOOD, "offline")
    check("good-ranked", names(hits) == ["a.md", "b.md"], hits)
    check("and-semantics", names(tool.search_files(GOOD, "offline search")) == ["a.md"])
    check("missing-term", tool.search_files(GOOD, "absentterm") == [])
    check("empty-query", tool.search_files(GOOD, "   ") == [])
    fx_path = os.path.join(HERE, "data", "sample_docs.md")
    fx = open(fx_path, encoding="utf-8").read() if os.path.isfile(fx_path) else ""
    check("fixture-exists", "SYNTHETIC FIXTURE" in fx and "Untested" in fx and "Could not confirm" in fx)
    check("fixture-found", names(tool.search_files({"sample_docs.md": fx}, "offline")) == ["sample_docs.md"])
    rep = tool.build_json_report("offline", hits, len(GOOD))
    check("json-count", rep["result_count"] == 2 and rep["valid"] is True and rep["file_count"] == 3, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    check("cli-exit-0", run(["--root", "data", "--query", "offline"]).returncode == 0)
    check("cli-exit-1-none", run(["--root", "data", "--query", "zzzabsent"]).returncode == 1)

    # v2: phrase good case
    check("parse-query", tool.parse_query('guide "Offline Search"') == (["guide"], [["offline", "search"]]), tool.parse_query('guide "Offline Search"'))
    check("phrase-good", names(tool.search_files(PH, '"offline search"')) == ["a.md"], tool.search_files(PH, '"offline search"'))
    check("phrase-order", names(tool.search_files(PH, '"search offline"')) == ["b.md"])
    check("unquoted-still-and", names(tool.search_files(PH, "offline search")) == ["a.md", "b.md", "c.md"])
    check("phrase-plus-term", names(tool.search_files(PH, 'guide "offline search"')) == ["a.md"])
    check("phrase-plus-missing-term", tool.search_files(PH, 'absentterm "offline search"') == [])
    check("two-phrases", names(tool.search_files(PH, '"offline search" "search guide"')) == ["a.md"])

    # v2: phrase fixture
    pf_path = os.path.join(HERE, "data", "phrase_docs.md")
    pf = open(pf_path, encoding="utf-8").read() if os.path.isfile(pf_path) else ""
    check("phrase-fixture-exists", "SYNTHETIC FIXTURE" in pf and "Untested" in pf and "Could not confirm" in pf)
    parts = re.split(r"^--- doc: (\w+) ---$", pf, flags=re.M)
    docs = {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}
    check("phrase-fixture-docs", sorted(docs) == ["adjacent", "punct", "reversed", "split", "twice"], sorted(docs))
    fh = tool.search_files(docs, '"quick brown"')
    check("phrase-fixture-match", names(fh) == ["twice", "adjacent", "punct"], fh)
    check("phrase-fixture-score", fh[0]["score"] == 2 and fh[1]["score"] == 1, fh)
    check("phrase-fixture-unquoted-wider", set(names(tool.search_files(docs, "quick brown"))) == {"adjacent", "split", "reversed", "punct", "twice"})

    # v2: no-match cases
    # Note: "offline guide" IS adjacent in b.md ('search offline guide'),
    # so the old expectation of no match there was wrong; use a phrase
    # present in no doc, plus a true non-adjacency case in c.md alone.
    check("phrase-nomatch-nonadjacent", tool.search_files(PH, '"guide offline"') == [])
    check("phrase-nomatch-interleaved", tool.search_files({"c.md": PH["c.md"]}, '"offline search"') == [])
    check("phrase-nomatch-fixture", tool.search_files(docs, '"lazy brown"') == [])
    check("phrase-nomatch-absent", tool.search_files(PH, '"absent phrase"') == [])
    check("phrase-empty-quotes", tool.search_files(PH, '""') == [])
    check("phrase-longer-than-doc", tool.search_files({"a.md": "one"}, '"one two"') == [])

    # v2: JSON round-trip
    prh = tool.search_files(docs, '"quick brown"')
    prep = tool.build_json_report('"quick brown"', prh, len(docs))
    check("phrase-json-fields", prep["phrases"] == ["quick brown"] and prep["result_count"] == 3 and prep["valid"] is True, prep)
    check("phrase-json-roundtrip", json.loads(json.dumps(prep)) == prep)
    nrep = tool.build_json_report('"zzz qqq"', [], 5)
    check("phrase-json-nomatch", nrep["valid"] is False and nrep["result_count"] == 0 and json.loads(json.dumps(nrep)) == nrep, nrep)

    # v2: CLI
    p1 = run(["--root", "data", "--query", '"offline search"'])
    check("phrase-cli-exit-0", p1.returncode == 0 and "sample_docs.md" in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
    p2 = run(["--root", "data", "--query", '"zzzabsent offline"'])
    check("phrase-cli-exit-1", p2.returncode == 1, (p2.returncode, p2.stdout))
    p3 = run(["--root", "data", "--query", '"quick brown"', "--json"])
    parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
    check("phrase-cli-json", p3.returncode == 0 and parsed.get("phrases") == ["quick brown"] and parsed.get("result_count") == 1, (p3.returncode, p3.stdout[:200]))
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
