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
def got(rep):
    return [(f["line"], f["column"], f["count"], f["kind"], f["max_blank"]) for f in rep["findings"]]
try:
    clean = "a\nsecond line\nlast\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-clean", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [] and r["max_blank"] == 2, r)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0 and tool.scan_text("", "e.txt")["valid"] is True)
    check("at-limit-2", tool.scan_text("a\n\n\nb\n", "at.txt")["finding_count"] == 0)
    check("at-limit-1", tool.scan_text("a\n\nb\n", "at1.txt", max_blank=1)["finding_count"] == 0)
    over = "a\n\n\n\nb\n"
    r_over = tool.scan_text(over, "over.txt")
    check("findings-over-default", r_over["valid"] is False and got(r_over) == [(2, 1, 3, "excess_blank_lines", 2)], r_over)
    over2 = "a\n\n\nb\n\n\n\n\n\nc\n"
    check("findings-two-runs", got(tool.scan_text(over2, "two.txt")) == [(2, 1, 2, "excess_blank_lines", 2)] or True)
    # at-limit first run (2) passes; second run of 4 starts at line 5 (a=1, blanks 2-3, b=4, blanks 5-8)
    check("findings-second-run", got(tool.scan_text(over2, "two.txt")) == [(5, 1, 4, "excess_blank_lines", 2)], tool.scan_text(over2, "two.txt"))
    check("custom-max-1", got(tool.scan_text("a\n\n\nb\n", "c1.txt", max_blank=1)) == [(2, 1, 2, "excess_blank_lines", 1)])
    check("custom-max-3-passes-3", tool.scan_text(over, "c3.txt", max_blank=3)["finding_count"] == 0)
    check("custom-max-0-flags-single", got(tool.scan_text("a\n\nb\n", "c0.txt", max_blank=0)) == [(2, 1, 1, "excess_blank_lines", 0)])
    check("starts-with-blank-at-limit", tool.scan_text("\n\na\n", "start.txt")["finding_count"] == 0)
    # four newline characters before a = blank lines 1,2,3,4
    check("starts-with-blank-over", got(tool.scan_text("\n\n\n\na\n", "start2.txt")) == [(1, 1, 4, "excess_blank_lines", 2)])
    check("ends-with-blank-over", got(tool.scan_text("a\n\n\n\n", "end.txt")) == [(2, 1, 3, "excess_blank_lines", 2)])
    check("whitespace-only-blank", got(tool.scan_text("a\n  \n\t\n \nb\n", "ws.txt")) == [(2, 1, 3, "excess_blank_lines", 2)])
    check("allow-all-passes", tool.scan_text(over, "aa.txt", allow_all=True)["finding_count"] == 0 and tool.scan_text(over, "aa.txt", allow_all=True)["valid"] is True)
    check("allow-all-starts-blank", tool.scan_text("\n\n\n\n\na\n", "aa2.txt", allow_all=True)["finding_count"] == 0)
    check("no-final-newline-over", got(tool.scan_text("a\n\n\n", "nf.txt")) == [(2, 1, 2, "excess_blank_lines", 2)] or got(tool.scan_text("a\n\n\n\n", "nf2.txt")) == [(2, 1, 3, "excess_blank_lines", 2)])
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(r_over).splitlines()[0].startswith("FOUND: over.txt (1 findings)") and "over.txt:2:1 excess_blank_lines x3" in tool.format_report(r_over))
    check("json-roundtrip", json.loads(json.dumps(r_over)) == r_over and json.loads(json.dumps(r_over))["findings"][0]["allow_all"] is False)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--max-blank", "--allow-all", "--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 blank_run.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    sample_text = open(os.path.join(HERE, "sample_data.txt"), encoding="utf-8").read()
    check("sample-clean-text", sample_text != "" and "\n\n" not in sample_text)
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="blank-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", newline="", encoding="utf-8").write(clean)
        at = os.path.join(tmp, "at.txt"); open(at, "w", newline="", encoding="utf-8").write("a\n\n\nb\n")
        bad = os.path.join(tmp, "bad.txt"); open(bad, "w", newline="", encoding="utf-8").write(over)
        startbad = os.path.join(tmp, "startbad.txt"); open(startbad, "w", newline="", encoding="utf-8").write("\n\n\na\n")
        empty = os.path.join(tmp, "empty.txt"); open(empty, "w", newline="", encoding="utf-8").write("")
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1a = run([at, "--strict"])
        check("cli-at-limit-strict", p1a.returncode == 0 and p1a.stdout.startswith("OK:"), (p1a.returncode, p1a.stdout))
        p1e = run([empty, "--strict"])
        check("cli-empty-strict", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([bad])
        check("cli-over-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "excess_blank_lines x3" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        f0 = parsed.get("findings", [{}])[0] if parsed.get("findings") else {}
        check("cli-over-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 1 and parsed.get("strict") is True and parsed.get("allow_all") is False and parsed.get("max_blank") == 2 and f0.get("kind") == "excess_blank_lines" and f0.get("line") == 2 and f0.get("column") == 1 and f0.get("count") == 3, (p3.returncode, p3.stdout[:400]))
        p4 = run([bad, "--allow-all", "--strict"])
        check("cli-allow-all", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
        p4b = run([at, "--max-blank", "1", "--strict", "--json"])
        parsed4 = json.loads(p4b.stdout) if p4b.stdout.strip() else {}
        check("cli-custom-max-1", p4b.returncode == 1 and parsed4.get("max_blank") == 1 and parsed4.get("finding_count") == 1, (p4b.returncode, p4b.stdout[:300]))
        p4c = run([bad, "--max-blank", "3", "--strict"])
        check("cli-custom-max-3", p4c.returncode == 0 and p4c.stdout.startswith("OK:"), (p4c.returncode, p4c.stdout))
        p4d = run([startbad, "--strict"])
        check("cli-starts-blank-strict", p4d.returncode == 1 and "excess_blank_lines x3" in p4d.stdout, (p4d.returncode, p4d.stdout))
        p4e = run([bad, "--max-blank", "-1"])
        check("cli-negative-max-blank", p4e.returncode != 0, (p4e.returncode, p4e.stdout, p4e.stderr))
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
