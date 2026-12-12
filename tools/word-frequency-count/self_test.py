#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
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
try:
    text = "The cat sat. The CAT sat, dog! dog's toy?"
    r = tool.count_text(text, "t.txt")
    expected = Counter(["the", "cat", "sat", "the", "cat", "sat", "dog", "dog's", "toy"])
    check("totals", r["total"] == 9 and r["distinct"] == 6 and r["counts"] == dict(expected) and r["total"] == sum(expected.values()) and r["distinct"] == len(expected), r)
    check("words-order", r["words"][:3] == [{"word": "cat", "count": 2}, {"word": "sat", "count": 2}, {"word": "the", "count": 2}], r["words"])
    e = tool.count_text("", "e.txt")
    check("empty-text", e["total"] == 0 and e["distinct"] == 0 and e["counts"] == {} and e["words"] == [], e)
    check("punctuation-only", tool.count_text("!!! ... ,,,\n", "p.txt")["total"] == 0)
    cs = tool.count_text("The the THE", "c.txt", case_sensitive=True)
    check("case-sensitive", cs["total"] == 3 and cs["distinct"] == 3 and cs["counts"] == {"The": 1, "the": 1, "THE": 1}, cs)
    check("case-insensitive", tool.count_text("The the THE", "c.txt")["distinct"] == 1)
    top = tool.count_text(text, "t.txt", top=2)
    check("top-limit-keeps-totals", len(top["words"]) == 2 and top["total"] == 9 and top["distinct"] == 6 and len(top["counts"]) == 6, top)
    check("stateless-rescan", tool.count_text(text, "t.txt") == tool.count_text(text, "t.txt") and tool.count_text("", "e.txt")["total"] == 0)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: t.txt (9 words, 6 distinct)"))
    check("format-found", "cat x2" in tool.format_report(r))
    check("json-roundtrip", json.loads(json.dumps(r)) == r)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--case-sensitive", "--top", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 word_frequency.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["total"] == 16 and rs["distinct"] == 11 and rs["counts"].get("the") == 4, rs)
    tmp = tempfile.mkdtemp(prefix="wordfreq-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8", newline="").write(text + "\n")
        empty = os.path.join(tmp, "empty.txt"); open(empty, "w", encoding="utf-8").write("")
        p1 = run([good])
        check("cli-good", p1.returncode == 0 and p1.stdout.startswith("OK:") and "cat x2" in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty])
        check("cli-empty", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([good, "--json", "--top", "2"])
        parsed = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json-top", p2.returncode == 0 and parsed.get("total") == 9 and parsed.get("distinct") == 6 and len(parsed.get("words", [])) == 2, (p2.returncode, p2.stdout[:400]))
        p3 = run([good, "--case-sensitive", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-case-sensitive", p3.returncode == 0 and parsed3.get("case_sensitive") is True and parsed3.get("distinct") == 7, (p3.returncode, p3.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run(["sample_data.txt"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("OK:"), (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as ex:
    print("FAIL: exception %r" % ex); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
