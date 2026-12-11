#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("blank_lines", os.path.join(HERE, "blank_lines.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "blank_lines.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = "a\nb\n\nc\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-clean-single-blank", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [], r)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0)
    check("no-blank-lines", tool.scan_text("a\nb\nc\n", "n.txt")["finding_count"] == 0)
    text = "a\n\n\nb\n\n\n\nc\n"
    r2 = tool.scan_text(text, "a.txt")
    got = [(f["line"], f["column"], f["count"], f["kind"], f["end_line"], f["max_blank"]) for f in r2["findings"]]
    check("findings-found", r2["valid"] is False and r2["finding_count"] == 2 and got == [(2, 1, 2, "consecutive_blank_lines", 3, 1), (5, 1, 3, "consecutive_blank_lines", 7, 1)], r2)
    check("custom-max-2", [(f["line"], f["count"]) for f in tool.scan_text(text, "m.txt", max_blank=2)["findings"]] == [(5, 3)])
    check("custom-max-0", [(f["line"], f["count"], f["end_line"]) for f in tool.scan_text("a\n\nb\n", "z.txt", max_blank=0)["findings"]] == [(2, 1, 2)])
    check("whitespace-only-blank", [(f["line"], f["count"]) for f in tool.scan_text("a\n  \n\t\nb\n", "w.txt")["findings"]] == [(2, 2)])
    check("leading-run", [(f["line"], f["count"]) for f in tool.scan_text("\n\na\n", "l.txt")["findings"]] == [(1, 2)])
    check("trailing-run", [(f["line"], f["count"], f["end_line"]) for f in tool.scan_text("a\n\n\n", "t.txt")["findings"]] == [(2, 2, 3)])
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(r2).splitlines()[0].startswith("FOUND: a.txt (2 findings)") and "a.txt:2:1 consecutive_blank_lines x2" in tool.format_report(r2))
    check("json-roundtrip", json.loads(json.dumps(r2)) == r2)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--max-blank", "--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 blank_lines.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="blanklines-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8").write(clean)
        bad = os.path.join(tmp, "bad.txt"); open(bad, "w", encoding="utf-8").write(text)
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([bad])
        check("cli-findings-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "consecutive_blank_lines" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-findings-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 2 and parsed.get("strict") is True and parsed.get("max_blank") == 1 and parsed.get("findings", [{}])[0].get("kind") == "consecutive_blank_lines" and parsed.get("findings", [{}])[0].get("count") == 2, (p3.returncode, p3.stdout[:400]))
        p4 = run([bad, "--max-blank", "3", "--strict"])
        check("cli-custom-max-blank", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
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
