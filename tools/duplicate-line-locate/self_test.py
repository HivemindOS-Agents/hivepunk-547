#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("duplicate_line", os.path.join(HERE, "duplicate_line.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "duplicate_line.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = "a\nb\nc\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-clean", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [], r)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0 and tool.scan_text("", "e.txt")["valid"] is True)
    check("blank-lines-ignored", tool.scan_text("\n\n\n", "b.txt")["finding_count"] == 0 and tool.scan_text("a\n\n\nb\n\n", "b2.txt")["finding_count"] == 0)
    dup = "a\nb\na\n"
    r_dup = tool.scan_text(dup, "dup.txt")
    got = [(f["line"], f["column"], f["count"], f["kind"], f["first_line"]) for f in r_dup["findings"]]
    check("findings-dup", r_dup["valid"] is False and r_dup["finding_count"] == 1 and got == [(3, 1, 2, "duplicate_line", 1)], r_dup)
    triple = tool.scan_text("x\ny\nx\nx\n", "t.txt")
    got_t = [(f["line"], f["count"], f["first_line"]) for f in triple["findings"]]
    check("findings-triple", triple["finding_count"] == 2 and got_t == [(3, 2, 1), (4, 3, 1)], triple)
    check("stateless-rescan", tool.scan_text(dup, "dup.txt") == r_dup and tool.scan_text(dup, "dup.txt") == tool.scan_text(dup, "dup.txt"))
    check("case-sensitive-default", tool.scan_text("Alpha\nalpha\n", "c.txt")["finding_count"] == 0)
    ci = tool.scan_text("Alpha\nalpha\nALPHA\n", "ci.txt", ignore_case=True)
    got_ci = [(f["line"], f["count"], f["first_line"], f["ignore_case"]) for f in ci["findings"]]
    check("ignore-case", ci["finding_count"] == 2 and got_ci == [(2, 2, 1, True), (3, 3, 1, True)], ci)
    check("whitespace-matters", tool.scan_text("a\na \n a\n", "w.txt")["finding_count"] == 0)
    check("whitespace-blank-ignored", tool.scan_text("a\n \n\t\na\n", "wb.txt")["finding_count"] == 1)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(r_dup).splitlines()[0].startswith("FOUND: dup.txt (1 findings)") and "dup.txt:3:1 duplicate_line x2" in tool.format_report(r_dup))
    check("json-roundtrip", json.loads(json.dumps(r_dup)) == r_dup and json.loads(json.dumps(r_dup))["findings"][0]["first_line"] == 1)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--ignore-case", "--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 duplicate_line.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="dup-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8").write(clean)
        bad = os.path.join(tmp, "bad.txt"); open(bad, "w", encoding="utf-8").write(dup)
        ci_file = os.path.join(tmp, "ci.txt"); open(ci_file, "w", encoding="utf-8").write("Alpha\nalpha\n")
        empty = os.path.join(tmp, "empty.txt"); open(empty, "w", encoding="utf-8").write("")
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty, "--strict"])
        check("cli-empty-strict", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([bad])
        check("cli-dup-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "duplicate_line x2" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        f0 = parsed.get("findings", [{}])[0] if parsed.get("findings") else {}
        check("cli-dup-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 1 and parsed.get("strict") is True and parsed.get("ignore_case") is False and f0.get("kind") == "duplicate_line" and f0.get("line") == 3 and f0.get("column") == 1 and f0.get("count") == 2 and f0.get("first_line") == 1, (p3.returncode, p3.stdout[:400]))
        p4 = run([ci_file, "--ignore-case", "--strict", "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-ignore-case", p4.returncode == 1 and parsed4.get("finding_count") == 1 and parsed4.get("ignore_case") is True, (p4.returncode, p4.stdout[:400]))
        p4b = run([ci_file, "--strict"])
        check("cli-case-sensitive", p4b.returncode == 0 and p4b.stdout.startswith("OK:"), (p4b.returncode, p4b.stdout))
        p5 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed5 = json.loads(p5.stdout) if p5.stdout.strip() else {}
        check("cli-missing-file", p5.returncode == 1 and parsed5.get("valid") is False and parsed5.get("errors", [{}])[0].get("type") == "file_not_found", (p5.returncode, p5.stdout[:300]))
        p6 = run(["sample_data.txt"])
        check("cli-sample", p6.returncode == 0 and p6.stdout.startswith("OK:"), (p6.returncode, p6.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
