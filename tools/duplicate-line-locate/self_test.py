#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("duplicate_line_locate", os.path.join(HERE, "duplicate_line_locate.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "duplicate_line_locate.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "cat sat\ndog\ncat sat\n\n\nCat sat\n  cat sat  \n", "b.txt": "cat sat\nunique\n"}
try:
    rows = tool.build_index(FILES)
    check("count-rows", rows == [{"file": "a.md", "line": 1, "column": 1, "text": "cat sat", "count": 3}, {"file": "a.md", "line": 3, "column": 1, "text": "cat sat", "count": 3}, {"file": "a.md", "line": 7, "column": 1, "text": "cat sat", "count": 3}], rows)
    check("per-file-not-global", tool.search_text(FILES["b.txt"], "b.txt") == [])
    check("case-sensitive", [r["text"] for r in tool.search_text("Cat\ncat\n", "a.md")] == [])
    check("blank-excluded", tool.search_text("\n\n  \n", "a.md") == [] and tool.build_index({"a.md": ""}) == [])
    check("indented-stripped", tool.search_text("  cat  \ncat\n", "a.md") == [{"file": "a.md", "line": 1, "column": 1, "text": "cat", "count": 2}, {"file": "a.md", "line": 2, "column": 1, "text": "cat", "count": 2}])
    check("internal-spacing-kept", tool.search_text("cat  sat\ncat sat\n", "a.md") == [])
    check("unique-lines", tool.search_text("a\nb\nc\n", "a.md") == [])
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    check("format", tool.format_row({"file": "a.md", "line": 1, "column": 1, "text": "cat sat", "count": 3}) == "a.md:1:1 cat sat x3")
    rep = tool.build_json_report(rows, 2)
    check("json-fields", rep["tool"] == "duplicate-line-locate" and rep["valid"] is True and rep["file_count"] == 2 and rep["match_count"] == 3, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "text", "count"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["a.md", "1", "1", "cat sat", "3"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text", "count"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--json", "--csv"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 duplicate_line_locate.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="dll-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("dog\ndog\ndog")
        p1 = run(["--root", tmp])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:1:1 cat sat x3" in p1.stdout and "doc.md:7:1 cat sat x3" in p1.stdout and "skip.log" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--json"])
        parsed2 = json.loads(p2.stdout) if p2.stdout.strip() else {}
        # p2 is the duplicate case via json flag; exit-1 case uses a clean dir below
        check("cli-json", p2.returncode == 0 and parsed2.get("match_count") == 3 and parsed2.get("file_count") == 1, (p2.returncode, p2.stdout[:200]))
        p3 = run(["--root", tmp, "--csv"])
        check("cli-csv", p3.returncode == 0 and p3.stdout.splitlines()[0] == "file,line,column,text,count" and "doc.md,1,1,cat sat,3" in p3.stdout, (p3.returncode, p3.stdout[:200]))
        clean = os.path.join(tmp, "clean"); os.mkdir(clean)
        open(os.path.join(clean, "one.md"), "w", encoding="utf-8").write("a\nb\n")
        p4 = run(["--root", clean])
        check("cli-exit-1-none", p4.returncode == 1 and p4.stdout.strip() == "No matches.", (p4.returncode, p4.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
