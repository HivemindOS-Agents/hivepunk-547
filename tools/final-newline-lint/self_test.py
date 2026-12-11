#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("final_newline", os.path.join(HERE, "final_newline.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "final_newline.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = "all clean\nnothing here\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-clean", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [], r)
    text = "ok\nbad end"
    r2 = tool.scan_text(text, "a.txt")
    got = [(f["line"], f["column"], f["count"], f["kind"]) for f in r2["findings"]]
    check("findings-found", r2["valid"] is False and r2["finding_count"] == 1 and got == [(2, 8, 1, "missing_final_newline")], r2)
    check("single-line-missing", [(f["line"], f["column"]) for f in tool.scan_text("abc", "s.txt")["findings"]] == [(1, 4)])
    check("crlf-ending-ok", tool.scan_text("a\r\n", "c.txt")["finding_count"] == 0)
    check("extra-blank-lines-ok", tool.scan_text("a\n\n", "b.txt")["finding_count"] == 0)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(r2).splitlines()[0].startswith("FOUND: a.txt (1 findings)") and "a.txt:2:8 missing_final_newline x1" in tool.format_report(r2))
    check("json-roundtrip", json.loads(json.dumps(r2)) == r2)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 final_newline.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:300]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="finalnl-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8", newline="").write(clean)
        bad = os.path.join(tmp, "bad.txt"); open(bad, "w", encoding="utf-8", newline="").write(text)
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([bad])
        check("cli-findings-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "missing_final_newline" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-findings-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 1 and parsed.get("strict") is True and parsed.get("findings", [{}])[0].get("kind") == "missing_final_newline", (p3.returncode, p3.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("valid") is False and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run(["sample_data.txt"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("OK:"), (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
