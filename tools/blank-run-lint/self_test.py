#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("blank_run", os.path.join(HERE, "blank_run.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "blank_run.py")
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
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0)
    check("at-limit", tool.scan_text("a\n\n\nb\n", "a.txt")["finding_count"] == 0)
    check("whitespace-blank-at-limit", tool.scan_text("a\n \n\t\nb\n", "w.txt")["finding_count"] == 0)
    over = tool.scan_text("a\n\n\n\nb\n", "over.txt")
    got = [(f["line"], f["column"], f["count"], f["kind"]) for f in over["findings"]]
    check("findings-over", over["valid"] is False and over["finding_count"] == 1 and got == [(2, 1, 3, "excess_blank_lines")], over)
    # Second run: a prior scan must not leak state into this one.
    first = tool.scan_text("x\n\n\ny\n", "one.txt")
    check("findings-first-run-clean", first["finding_count"] == 0, first)
    two = "a\nb\nc\nd\n\n\n\n\ne\n"
    r_second = tool.scan_text(two, "two.txt")
    got2 = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_second["findings"]]
    check("findings-second-run", r_second["finding_count"] == 1 and got2 == [(5, 1, 4, "excess_blank_lines")], r_second)
    check("stateless-rescan", tool.scan_text(two, "two.txt") == r_second and tool.scan_text(two, "two.txt") == tool.scan_text(two, "two.txt"))
    check("starts-blank-over", [(f["line"], f["count"]) for f in tool.scan_text("\n\n\na\n", "s.txt")["findings"]] == [(1, 3)])
    check("custom-max-1", tool.scan_text("a\n\nb\n", "c.txt", max_blank=1)["finding_count"] == 0 and tool.scan_text("a\n\n\nb\n", "c.txt", max_blank=1)["finding_count"] == 1)
    check("custom-max-3", tool.scan_text("a\n\n\n\nb\n", "c3.txt", max_blank=3)["finding_count"] == 0)
    check("allow-all", tool.scan_text("a\n\n\n\n\n\nb\n", "aa.txt", allow_all=True)["finding_count"] == 0)
    check("multiple-runs", [(f["line"], f["count"]) for f in tool.scan_text("a\n\n\n\nb\n\n\n\nc\n", "m.txt")["findings"]] == [(2, 3), (6, 3)])
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(over).splitlines()[0].startswith("FOUND: over.txt (1 findings)") and "over.txt:2:1 excess_blank_lines x3" in tool.format_report(over))
    check("json-roundtrip", json.loads(json.dumps(over)) == over)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--max-blank", "--allow-all", "--strict", "--json"}
    check("readme-usage-untested", documented == real_flags and all(f in help_out for f in real_flags) and "python3 blank_run.py" in readme and "python3 self_test.py" in readme and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="blank-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8").write(clean)
        bad = os.path.join(tmp, "bad.txt"); open(bad, "w", encoding="utf-8").write(two)
        starts = os.path.join(tmp, "starts.txt"); open(starts, "w", encoding="utf-8").write("\n\n\na\n")
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([bad])
        check("cli-bad-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "excess_blank_lines x4" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        f0 = parsed.get("findings", [{}])[0] if parsed.get("findings") else {}
        check("cli-bad-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 1 and parsed.get("max_blank") == 2 and parsed.get("allow_all") is False and f0.get("line") == 5 and f0.get("column") == 1 and f0.get("count") == 4 and f0.get("kind") == "excess_blank_lines", (p3.returncode, p3.stdout[:400]))
        p4 = run([bad, "--max-blank", "4", "--strict"])
        check("cli-custom-max-1", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
        p4b = run([bad, "--max-blank", "3", "--strict"])
        check("cli-custom-max-3", p4b.returncode == 1 and "FOUND:" in p4b.stdout, (p4b.returncode, p4b.stdout))
        p4c = run([bad, "--allow-all", "--strict"])
        check("cli-allow-all", p4c.returncode == 0 and p4c.stdout.startswith("OK:"), (p4c.returncode, p4c.stdout))
        p5 = run([starts, "--strict"])
        check("cli-starts-blank-strict", p5.returncode == 1 and "starts.txt:1:1" in p5.stdout, (p5.returncode, p5.stdout))
        p6 = run([good, "--max-blank", "-1"])
        check("cli-negative-max-blank", p6.returncode != 0, (p6.returncode, p6.stdout, p6.stderr))
        p7 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed7 = json.loads(p7.stdout) if p7.stdout.strip() else {}
        check("cli-missing-file", p7.returncode == 1 and parsed7.get("valid") is False and parsed7.get("errors", [{}])[0].get("type") == "file_not_found", (p7.returncode, p7.stdout[:300]))
        p8 = run(["sample_data.txt"])
        check("cli-sample", p8.returncode == 0 and p8.stdout.startswith("OK:"), (p8.returncode, p8.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
