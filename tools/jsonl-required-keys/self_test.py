#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("jsonl_required_keys", os.path.join(HERE, "jsonl_required_keys.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "jsonl_required_keys.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
GOOD = '{"id": 1, "name": "alice"}\n\n{"id": 2, "name": "bob"}\n'
try:
    r = tool.check_text(GOOD, ["id", "name"], "good.jsonl")
    check("passing", r["valid"] is True and r["record_count"] == 2 and r["blank_line_count"] == 1 and r["errors"] == [], r)
    check("passing-no-require", tool.check_text(GOOD, [])["valid"] is True)
    check("require-normalize-repeat-comma-dedupe", tool.normalize_required(["id,name", " id ", "value"]) == ["id", "name", "value"])
    r2 = tool.check_text('{"id": 1}\nnot json\n{"name": "x"}\n', ["id", "name"], "bad.jsonl")
    check("invalid-json", r2["valid"] is False and r2["invalid_json_lines"] == [2], r2)
    check("missing-key", r2["missing_key_lines"] == [1, 3] and any(e["type"] == "missing_keys" and e["line"] == 1 and e["keys"] == ["name"] for e in r2["errors"]), r2)
    r3 = tool.check_text('{"id": 1, "": 2}\n{"id": 2, "  ": 3}\n', ["id"], "blank.jsonl")
    check("blank-key", r3["valid"] is False and r3["blank_key_lines"] == [1, 2] and [e["line"] for e in r3["errors"] if e["type"] == "blank_key"] == [1, 2], r3)
    r4 = tool.check_text('{"id": 1, "id": 2, "name": "a"}\n{"id": 3, "name": "b"}\n', ["id", "name"], "dup.jsonl")
    check("duplicate-key", r4["valid"] is False and r4["duplicate_key_lines"] == [1] and any(e["type"] == "duplicate_key" and e["keys"] == ["id"] for e in r4["errors"]), r4)
    r5 = tool.check_text('[1, 2]\n"hi"\n', ["id"], "arr.jsonl")
    check("not-object", r5["valid"] is False and [e["type"] for e in r5["errors"]].count("not_object") == 2 and r5["missing_key_lines"] == [1, 2], r5)
    r6 = tool.check_text("", ["id"], "empty.jsonl")
    check("empty-file", r6["valid"] is True and r6["record_count"] == 0, r6)
    check("format-ok", tool.format_report(r).startswith("OK: good.jsonl"))
    check("format-bad", tool.format_report(r2).startswith("INVALID: bad.jsonl") and "ERROR: bad.jsonl:2: invalid_json:" in tool.format_report(r2), tool.format_report(r2))
    check("json-roundtrip", json.loads(json.dumps(r2)) == r2)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--require", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 jsonl_required_keys.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:300]))
    sample = os.path.join(HERE, "sample_data.jsonl")
    check("sample-file", tool.check_file(sample, ["id", "name", "value"])["valid"] is True, tool.check_file(sample, ["id", "name", "value"]))
    tmp = tempfile.mkdtemp(prefix="jrk-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.jsonl"); open(good, "w", encoding="utf-8").write(GOOD)
        bad = os.path.join(tmp, "bad.jsonl"); open(bad, "w", encoding="utf-8").write('{"id": 1, "id": 2}\noops\n{"id": 3, "": 1}\n')
        p1 = run([good, "--require", "id", "--require", "name"])
        check("cli-passing", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([good, "--require", "id,email"])
        check("cli-missing-exit1", p2.returncode == 1 and "missing_keys" in p2.stdout and "email" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--require", "id", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json-invalid-dup-blank", p3.returncode == 1 and parsed.get("valid") is False and parsed.get("invalid_json_lines") == [2] and parsed.get("duplicate_key_lines") == [1] and parsed.get("blank_key_lines") == [3], (p3.returncode, p3.stdout[:500]))
        p4 = run([os.path.join(tmp, "nope.jsonl"), "--require", "id", "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("valid") is False and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run(["sample_data.jsonl", "--require", "id,name,value"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("OK:"), (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
