#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("csv_required_columns", os.path.join(HERE, "csv_required_columns.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "csv_required_columns.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
GOOD = "id,name,value\n1,alice,10\n2,bob,20\n"
try:
    r = tool.check_text(GOOD, ["id", "name", "value"], "good.csv")
    check("passing", r["valid"] is True and r["columns"] == ["id", "name", "value"] and r["missing_columns"] == [] and r["duplicate_columns"] == [] and r["empty_rows"] == [] and r["ragged_rows"] == [] and r["row_count"] == 2 and r["errors"] == [], r)
    check("passing-no-require", tool.check_text(GOOD, [])["valid"] is True)
    check("require-comma-normalize", tool.normalize_required(["id,name", " value "]) == ["id", "name", "value"])
    r2 = tool.check_text(GOOD, ["id", "email"], "x.csv")
    check("missing-column", r2["valid"] is False and r2["missing_columns"] == ["email"] and any("missing" in e for e in r2["errors"]), r2)
    r3 = tool.check_text("id,name,id\n1,alice,9\n", ["id", "name"], "dup.csv")
    check("duplicate-column", r3["valid"] is False and r3["duplicate_columns"] == ["id"] and r3["missing_columns"] == [], r3)
    r4 = tool.check_text("id,name,value\n1,alice,10\n2,bob\n3,carol,30,extra\n", ["id"], "rag.csv")
    check("ragged-row", r4["valid"] is False and r4["ragged_rows"] == [{"line": 3, "expected": 3, "got": 2}, {"line": 4, "expected": 3, "got": 4}], r4)
    r5 = tool.check_text("id,name\n1,alice\n\n2,bob\n", ["id", "name"], "empty.csv")
    check("empty-row", r5["valid"] is False and r5["empty_rows"] == [3], r5)
    r6 = tool.check_text("", ["id"], "emptyfile.csv")
    check("empty-file", r6["valid"] is False and r6["missing_columns"] == ["id"] and r6["columns"] == [], r6)
    check("format-ok", tool.format_report(r).startswith("OK: good.csv"))
    check("format-bad", tool.format_report(r2).startswith("INVALID: x.csv") and "ERROR: missing" in tool.format_report(r2))
    check("json-roundtrip", json.loads(json.dumps(r)) == r)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--require", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 csv_required_columns.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:300]))
    sample = os.path.join(HERE, "sample_data.csv")
    check("sample-file", tool.check_file(sample, ["id", "name", "value"])["valid"] is True, tool.check_file(sample, ["id", "name", "value"]))
    tmp = tempfile.mkdtemp(prefix="crc-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.csv"); open(good, "w", encoding="utf-8").write(GOOD)
        bad = os.path.join(tmp, "bad.csv"); open(bad, "w", encoding="utf-8").write("id,name,id\n1,alice,9\n2,bob\n")
        p1 = run([good, "--require", "id", "--require", "name"])
        check("cli-passing", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([good, "--require", "id,email"])
        check("cli-missing-exit1", p2.returncode == 1 and "missing columns: email" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--require", "id", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json-duplicate-ragged", p3.returncode == 1 and parsed.get("valid") is False and parsed.get("duplicate_columns") == ["id"] and parsed.get("ragged_rows") == [{"expected": 3, "got": 2, "line": 3}], (p3.returncode, p3.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.csv"), "--require", "id", "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("valid") is False, (p4.returncode, p4.stdout[:200]))
        p5 = run(["sample_data.csv", "--require", "id,name,value"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("OK:"), (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
