#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_word_frequency", os.path.join(HERE, "offline_word_frequency.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_word_frequency.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "Cat sat cat\nDog dog DOG\ncat!\n", "b.txt": "Sat sat bird\n"}
try:
    rows = tool.build_index(FILES)
    check("count-rows", rows == [{"word": "cat", "count": 3}, {"word": "dog", "count": 3}, {"word": "sat", "count": 3}, {"word": "bird", "count": 1}], rows)
    check("sorted", rows == sorted(rows, key=lambda r: (-r["count"], r["word"])))
    check("case-folded", tool.count_words("Dog DOG dog") == {"dog": 3})
    check("apostrophe", tool.count_words("don't stop don't") == {"don't": 2, "stop": 1})
    check("punctuation-ignored", tool.count_words("cat, cat. cat!") == {"cat": 3} and tool.count_words("123 !!!") == {})
    check("empty", tool.build_index({}) == [] and tool.build_index({"a.md": ""}) == [] and tool.build_index({"a.md": "   \n"}) == [])
    check("top-limit", tool.build_index(FILES, top=2) == [{"word": "cat", "count": 3}, {"word": "dog", "count": 3}])
    check("min-count", [r["word"] for r in tool.build_index(FILES, min_count=3)] == ["cat", "dog", "sat"])
    check("top-and-min", [r["word"] for r in tool.build_index(FILES, top=1, min_count=3)] == ["cat"])
    check("totals", tool.totals(FILES)[:2] == (11, 4), tool.totals(FILES))
    check("format", tool.format_row({"word": "cat", "count": 3}) == "cat 3")
    rep = tool.build_json_report(rows, 2, 11, 4, 0, 1)
    check("json-fields", rep["tool"] == "offline-word-frequency" and rep["valid"] is True and rep["file_count"] == 2 and rep["total_words"] == 11 and rep["unique_words"] == 4 and rep["match_count"] == 4, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["word", "count"], parsed[:1])
    check("csv-count", len(parsed) == len(rows) + 1 and parsed[1] == ["cat", "3"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["word", "count"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--top", "--min-count", "--json", "--csv"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 offline_word_frequency.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="owf-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("zebra zebra zebra")
        p1 = run(["--root", tmp])
        check("cli-exit-0", p1.returncode == 0 and "cat 3" in p1.stdout and "dog 3" in p1.stdout and "zebra" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--min-count", "100"])
        check("cli-exit-1-none", p2.returncode == 1 and p2.stdout.strip() == "No matches.", (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--top", "2", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("match_count") == 2 and parsed3.get("total_words") == 7 and parsed3.get("unique_words") == 3, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "word,count" and "cat,3" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
