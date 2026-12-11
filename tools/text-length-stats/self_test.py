#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
from collections import Counter
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("text_stats", os.path.join(HERE, "text_stats.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "text_stats.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    sample_text = "the quick brown fox jumps over the lazy dog\nthe fox runs\n"
    expected = Counter({"the": 3, "fox": 2, "quick": 1, "brown": 1, "jumps": 1, "over": 1, "lazy": 1, "dog": 1, "runs": 1})
    r = tool.analyze_text(sample_text, "a.txt")
    check("totals-match-counter", r["total_words"] == 11 and r["total_words"] == sum(expected.values()) and r["unique_words"] == 9 and r["unique_words"] == len(expected) and Counter(r["frequencies"]) == expected, r)
    check("lines-and-chars", r["total_lines"] == 2 and r["total_characters"] == len(sample_text) and r["characters_without_whitespace"] == len(sample_text.replace(" ", "").replace("\n", "")), r)
    check("longest-word", r["longest_word_length"] == 5, r)
    e = tool.analyze_text("", "e.txt")
    check("empty-text", e["total_words"] == 0 and e["unique_words"] == 0 and e["total_lines"] == 0 and e["frequencies"] == {} and e["longest_word_length"] == 0, e)
    p = tool.analyze_text("Hello, HELLO! hello... don't DON'T stop.", "p.txt")
    check("case-and-punctuation", p["frequencies"] == {"hello": 3, "don't": 2, "stop": 1} or Counter(p["frequencies"]) == Counter({"hello": 3, "don't": 2, "stop": 1}), p)
    check("tokenize-apostrophe", tool.tokenize("It's John's book.") == ["it's", "john's", "book"])
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: a.txt (11 words, 9 unique, 2 lines"))
    check("format-word-line", "the: 3" in tool.format_report(r).splitlines())
    check("json-roundtrip", json.loads(json.dumps(r)) == r)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 text_stats.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:300]))
    rs = tool.analyze_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["total_words"] == 11 and rs["unique_words"] == 9 and Counter(rs["frequencies"]) == expected and not rs["errors"], rs)
    tmp = tempfile.mkdtemp(prefix="textstats-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8").write(sample_text)
        p1 = run([good])
        check("cli-ok", p1.returncode == 0 and p1.stdout.startswith("OK:") and "the: 3" in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([good, "--json"])
        parsed = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json", p2.returncode == 0 and parsed.get("total_words") == 11 and parsed.get("unique_words") == 9 and Counter(parsed.get("frequencies", {})) == expected, (p2.returncode, p2.stdout[:400]))
        p3 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-missing-file", p3.returncode == 1 and parsed3.get("errors", [{}])[0].get("type") == "file_not_found", (p3.returncode, p3.stdout[:300]))
        p4 = run(["sample_data.txt"])
        check("cli-sample", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as ex:
    print("FAIL: exception %r" % ex); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
