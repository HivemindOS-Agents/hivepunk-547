#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
tool = load("word_frequency", "word_frequency.py")
alias = load("word_frequency_count", "word_frequency_count.py")
SCRIPT = os.path.join(HERE, "word_frequency.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    text = "The cat sat. The dog's toy! Cat sat?\n"
    r = tool.count_text(text, "t.txt")
    expected = {"cat": 2, "sat": 2, "the": 2, "dog": 1, "dog's": 1, "toy": 1}
    check("totals-case", r["total"] == 9 and r["distinct"] == 6 and r["total_words"] == 9 and r["distinct_words"] == 6 and r["counts"] == expected and r["counter"] == expected, r)
    check("alias-totals", alias.count_text(text, "t.txt")["counts"] == expected and alias.count_text(text, "t.txt")["total"] == 9)
    check("case-and-punct", tool.count_text("Cat, CAT! cat... dog's DOG'S", "x.txt")["counts"] == {"cat": 3, "dog's": 2})
    e = tool.count_text("", "e.txt")
    check("empty-text", e["total"] == 0 and e["distinct"] == 0 and e["counts"] == {}, e)
    check("stateless-rescan", tool.count_text(text, "t.txt") == tool.count_text(text, "t.txt") and tool.count_text("", "e.txt")["total"] == 0)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: t.txt (9 words, 6 distinct)"))
    check("format-counts", "dog's: 1" in tool.format_report(r) and "cat: 2" in tool.format_report(r))
    check("json-roundtrip", json.loads(json.dumps(r)) == r)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    check("readme-usage-untested", documented == {"--json"} and "--json" in help_out and "python3 word_frequency.py" in readme and "python3 self_test.py" in readme and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    tmp = tempfile.mkdtemp(prefix="wordfreq-test-", dir=HERE)
    try:
        f = os.path.join(tmp, "good.txt"); open(f, "w", encoding="utf-8", newline="").write(text)
        emp = os.path.join(tmp, "empty.txt"); open(emp, "w", encoding="utf-8").write("")
        p1 = run([f])
        check("cli-good", p1.returncode == 0 and p1.stdout.startswith("OK:") and "dog's: 1" in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([emp])
        check("cli-empty", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([f, "--json"])
        parsed = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json", p2.returncode == 0 and parsed.get("total") == 9 and parsed.get("distinct") == 6 and parsed.get("counts") == expected, (p2.returncode, p2.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run([os.path.join(tmp, "nope.txt")])
        check("cli-missing-text", p5.returncode == 1 and p5.stdout.startswith("PROBLEMS:"), (p5.returncode, p5.stdout[:300]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as ex:
    print("FAIL: exception %r" % ex); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
