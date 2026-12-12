#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("tsv_field", os.path.join(HERE, "tsv_field.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "tsv_field.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    text = "a\tb\tc\n1\t2\t3\nx\ty\np\tq\tr\n"
    r = tool.count_text(text, "t.tsv")
    check("totals", r["total_lines"] == 4 and r["total_fields"] == 11 and r["expected_fields"] == 3 and r["finding_count"] == 1, r)
    check("finding", r["findings"] == [{"file": "t.tsv", "line": 3, "column": 1, "count": 1, "kind": "inconsistent_fields", "fields": 2, "expected": 3}], r["findings"])
    check("valid-clean", tool.count_text("a\tb\n1\t2\n", "c.tsv")["valid"] is True)
    e = tool.count_text("", "e.tsv")
    check("empty-text", e["total_lines"] == 0 and e["total_fields"] == 0 and e["expected_fields"] == 0 and e["findings"] == [] and e["valid"] is True, e)
    check("blank-line-one-field", tool.count_text("\n", "b.tsv")["total_fields"] == 1 and tool.count_text("\n", "b.tsv")["expected_fields"] == 1)
    check("trailing-tab", tool.count_text("a\tb\t\n", "t.tsv")["total_fields"] == 3)
    check("tie-smallest-expected", tool.count_text("a\tb\tc\nx\ty\n", "tie.tsv")["expected_fields"] == 2)
    check("stateless-rescan", tool.count_text(text, "t.tsv") == tool.count_text(text, "t.tsv") and tool.count_text("", "e.tsv")["total_lines"] == 0)
    check("format-ok", tool.format_report(tool.count_text("a\tb\n", "t.tsv")).splitlines()[0].startswith("OK: t.tsv (1 lines, 2 fields, 0 findings)"))
    check("format-found", "inconsistent_fields x1 (fields=2 expected=3)" in tool.format_report(r))
    check("json-roundtrip", json.loads(json.dumps(r)) == r)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--json", "--strict"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 tsv_field.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.tsv"))
    check("sample-file", rs["total_lines"] == 4 and rs["total_fields"] == 12 and rs["expected_fields"] == 3 and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="tsv-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.tsv"); open(good, "w", encoding="utf-8", newline="").write("a\tb\n1\t2\n")
        bad = os.path.join(tmp, "bad.tsv"); open(bad, "w", encoding="utf-8", newline="").write(text)
        empty = os.path.join(tmp, "empty.tsv"); open(empty, "w", encoding="utf-8").write("")
        p1 = run([good])
        check("cli-good", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty])
        check("cli-empty", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([bad, "--json"])
        parsed = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-bad-nonstrict-exit0", p2.returncode == 0 and parsed.get("finding_count") == 1 and parsed.get("total_fields") == 11, (p2.returncode, p2.stdout[:400]))
        p3 = run([bad, "--strict", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-bad-strict-json", p3.returncode == 1 and parsed3.get("strict") is True and parsed3.get("findings", [{}])[0].get("line") == 3, (p3.returncode, p3.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.tsv"), "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run(["sample_data.tsv"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("OK:"), (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as ex:
    print("FAIL: exception %r" % ex); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
