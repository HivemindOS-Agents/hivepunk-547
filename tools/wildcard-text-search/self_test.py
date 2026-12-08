#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("wildcard_text_search", os.path.join(HERE, "wildcard_text_search.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "wildcard_text_search.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "# Guide\nThe quick brown fox\ncat catalog\n", "b.md": "CATS and dogs\na.b aXb\n"}
try:
    rows = tool.build_index(FILES, "c*t")
    # '*' is greedy ('.*'), finditer is non-overlapping per line:
    # 'cat catalog' -> one match from first c to last t;
    # 'CATS and dogs' -> one match. Total 2 (previously miscounted as 4).
    check("star-count", len(rows) == 2, rows)
    check("star-positions", [(r["file"],r["line"],r["column"]) for r in rows] == [("a.md",3,1),("b.md",1,1)], rows)
    check("positions-sorted", [(r["file"],r["line"],r["column"]) for r in rows] == sorted((r["file"],r["line"],r["column"]) for r in rows), rows)
    check("question", [r["column"] for r in tool.search_text("a.b axb ab", "a.md", "a?b")] == [1, 5], tool.search_text("a.b axb ab", "a.md", "a?b"))
    check("literal-dot", [r["column"] for r in tool.search_text("a.b axb", "a.md", "a.b")] == [1])
    check("case-insensitive", len(tool.build_index(FILES, "C*T")) == len(rows))
    check("star-only", len(tool.search_text("abc", "a.md", "*")) == 1)
    check("empty-pattern", tool.build_index(FILES, "") == [])
    check("missing", tool.build_index(FILES, "zebra*") == [])
    check("cross-line-no-match", tool.search_text("qui\nck", "a.md", "quick") == [])
    check("format", tool.format_row({"file":"a.md","line":2,"column":5,"text":"hi"}) == "a.md:2:5 hi")
    rep = tool.build_json_report(rows, "c*t", 2)
    check("json-fields", rep["tool"] == "wildcard-text-search" and rep["pattern"] == "c*t" and rep["valid"] is True and rep["match_count"] == len(rows), rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file","line","column","text"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file","line","column","text"]])
    # readme-usage-untested: README Usage must match actual CLI, and Untested section present
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme))
    documented -= {"--help"}
    real_flags = {"--root", "--pattern", "--json", "--csv"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 wildcard_text_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="wts-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("cat in ignored suffix")
        p1 = run(["--root", tmp, "--pattern", "c*t"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:2" not in p1.stdout and "doc.md:3:" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--pattern", "zebra*"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--pattern", "C*T", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count", 0) >= 1 and parsed3.get("pattern") == "C*T", (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--pattern", "c?t", "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "file,line,column,text", (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
