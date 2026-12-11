#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
from collections import Counter
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("word_frequency", os.path.join(HERE, "word_frequency.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "word_frequency.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
TEXT = "Cat, cat! CAT. Dog-dog? sat's SAT\nbird 123 123\n"
EXPECTED_TOKENS = ["cat", "cat", "cat", "dog", "dog", "sat", "s", "sat", "bird", "123", "123"]
EXPECTED_COUNTS = Counter({"cat": 3, "dog": 2, "sat": 2, "s": 1, "bird": 1, "123": 2})
try:
    check("tokenize-case-punct", tool.tokenize(TEXT) == EXPECTED_TOKENS, tool.tokenize(TEXT))
    total, unique, counts = tool.count_words(TEXT)
    check("totals", (total, unique, counts) == (11, 6, EXPECTED_COUNTS), (total, unique, counts))
    check("empty", tool.count_words("") == (0, 0, Counter()) and tool.count_words(" .,!\n") == (0, 0, Counter()))
    check("hyphen-apostrophe", tool.tokenize("well-known don't") == ["well", "known", "don", "t"], tool.tokenize("well-known don't"))
    check("count-files", tool.count_files({"a.txt": "Cat cat", "b.md": "dog CAT"}) == (4, 2, Counter({"cat": 3, "dog": 1})))
    check("sorted-rows", tool.sorted_rows(EXPECTED_COUNTS) == [("cat", 3), ("123", 2), ("dog", 2), ("sat", 2), ("bird", 1), ("s", 1)], tool.sorted_rows(EXPECTED_COUNTS))
    check("sorted-top", tool.sorted_rows(EXPECTED_COUNTS, 2) == [("cat", 3), ("123", 2)])
    check("format", tool.format_row(("cat", 3)) == "cat 3")
    rep = tool.build_json_report(11, EXPECTED_COUNTS, 0, 2)
    check("json-fields", rep["tool"] == "word-frequency-count" and rep["valid"] is True and rep["file_count"] == 2 and rep["total_words"] == 11 and rep["unique_words"] == 6 and rep["words"][0] == {"word": "cat", "count": 3}, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    check("json-empty-valid", tool.build_json_report(0, Counter())["valid"] is False)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(EXPECTED_COUNTS))))
    check("csv-header", parsed[0] == ["word", "count"], parsed[:1])
    check("csv-rows", parsed[1] == ["cat", "3"] and len(parsed) == 7, parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report(Counter())))) == [["word", "count"]])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--root", "--top", "--json", "--csv"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 word_frequency.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:200]))
    tmp = tempfile.mkdtemp(prefix="wf-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.txt"), "w", encoding="utf-8").write(TEXT)
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("zebra zebra\n")
        p1 = run(["--root", tmp])
        check("cli-exit-0", p1.returncode == 0 and p1.stdout.splitlines()[:2] == ["cat 3", "123 2"] and "zebra" not in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--json"])
        parsed2 = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json", p2.returncode == 0 and parsed2.get("total_words") == 11 and parsed2.get("unique_words") == 6 and parsed2.get("file_count") == 1, (p2.returncode, p2.stdout[:300]))
        p3 = run(["--root", tmp, "--csv", "--top", "1"])
        check("cli-csv-top", p3.returncode == 0 and p3.stdout.splitlines() == ["word,count", "cat,3"], (p3.returncode, p3.stdout))
        empty = os.path.join(tmp, "empty"); os.mkdir(empty)
        p4 = run(["--root", empty])
        check("cli-exit-1-none", p4.returncode == 1 and p4.stdout.strip() == "No words.", (p4.returncode, p4.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
