#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("line_length_locate", os.path.join(HERE, "line_length_locate.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "line_length_locate.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "cat\nlonger line here\n\n  dog  \ncat  sat\n", "b.txt": "hi\ncat\n"}
try:
    rows = tool.build_index(FILES, 3, 9)
    check("bounds-rows", rows == [{"file": "a.md", "line": 1, "column": 1, "text": "cat", "length": 3}, {"file": "a.md", "line": 4, "column": 1, "text": "dog", "length": 3}, {"file": "a.md", "line": 5, "column": 1, "text": "cat  sat", "length": 8}, {"file": "b.txt", "line": 2, "column": 1, "text": "cat", "length": 3}], rows)
    check("min-only", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", min_length=10)] == [2])
    check("max-only", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", max_length=3)] == [1, 4])
    check("exact-length", [r["line"] for r in tool.search_text(FILES["a.md"], "a.md", 3, 3)] == [1, 4])
    check("no-bounds", len(tool.search_text(FILES["a.md"], "a.md")) == 4)
    check("blank-excluded", tool.search_text("\n\n  \n", "a.md", 0, None) == [] and tool.build_index({"a.md": ""}) == [])
    check("indented-stripped-length", tool.search_text("   cat  \t\n", "a.md") == [{"file": "a.md", "line": 1, "column": 1, "text": "cat", "length": 3}])
    check("internal-spacing-counted", tool.search_text("a  b\na b\n", "a.md", 4, 4)[0]["length"] == 4 and len(tool.search_text("a  b\na b\n", "a.md", 4, 4)) == 1)
    check("inverted-bounds-empty", tool.search_text("cat\n", "a.md", 5, 3) == [] and tool.build_index(FILES, 9, 3) == [])
    check("none-in-range", tool.build_index(FILES, 100, None) == [])
    check("sorted", [(r["file"], r["line"], r["column"]) for r in rows] == sorted((r["file"], r["line"], r["column"]) for r in rows))
    check("format", tool.format_row({"file": "a.md", "line": 1, "column": 1, "text": "cat", "length": 3}) == "a.md:1:1 len=3 cat")
    rep = tool.build_json_report(rows, 2, 3, 9)
    check("json-fields", rep["tool"] == "line-length-locate" and rep["min_length"] == 3 and rep["max_length"] == 9 and rep["valid"] is True and rep["file_count"] == 2 and rep["match_count"] == 4, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    check("json-null-max", tool.build_json_report([], 0)["max_length"] is None)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["file", "line", "column", "text", "length"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["a.md", "1", "1", "cat", "3"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["file", "line", "column", "text", "length"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--min-length", "--max-length", "--json", "--csv"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 line_length_locate.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="lll-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("cat\ncat\n")
        p1 = run(["--root", tmp, "--min-length", "3", "--max-length", "9"])
        check("cli-exit-0", p1.returncode == 0 and "doc.md:1:1 len=3 cat" in p1.stdout and "len=8 cat  sat" in p1.stdout and "skip.log" not in p1.stdout and "longer" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--min-length", "3", "--max-length", "9", "--json"])
        parsed2 = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json", p2.returncode == 0 and parsed2.get("match_count") == 3 and parsed2.get("file_count") == 1 and parsed2.get("min_length") == 3 and parsed2.get("max_length") == 9, (p2.returncode, p2.stdout[:300]))
        p3 = run(["--root", tmp, "--min-length", "3", "--max-length", "9", "--csv"])
        check("cli-csv", p3.returncode == 0 and p3.stdout.splitlines()[0] == "file,line,column,text,length" and "doc.md,5,1,cat  sat,8" in p3.stdout, (p3.returncode, p3.stdout[:300]))
        p4 = run(["--root", tmp, "--min-length", "100"])
        check("cli-exit-1-none", p4.returncode == 1 and p4.stdout.strip() == "No matches.", (p4.returncode, p4.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
