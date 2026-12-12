#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("tab_indent", os.path.join(HERE, "tab_indent.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "tab_indent.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = "a\n  b\n    c\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-clean", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [], r)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0 and tool.scan_text("", "e.txt")["valid"] is True)
    check("blank-lines-ignored", tool.scan_text("a\n\t\n  \nb\n", "b.txt")["finding_count"] == 0)
    check("no-indent", tool.scan_text("a\nb\n", "n.txt")["finding_count"] == 0)
    check("tab-only-line", [(f["line"], f["column"], f["count"], f["kind"]) for f in tool.scan_text("\tabc\n", "t.txt")["findings"]] == [(1, 1, 1, "tab_indent")])
    bad = tool.scan_text("a\n\tb\n  \tc\n", "bad.txt")
    got = [(f["line"], f["column"], f["count"], f["kind"]) for f in bad["findings"]]
    check("findings-tabs", bad["valid"] is False and bad["finding_count"] == 2 and got == [(2, 1, 1, "tab_indent"), (3, 3, 1, "tab_indent")], bad)
    check("midline-tab-clean", tool.scan_text("a\tb\nc\n", "m.txt")["finding_count"] == 0)
    check("allow-tabs", tool.scan_text("a\n\tb\n", "aa.txt", allow_tabs=True)["finding_count"] == 0)
    check("stateless-rescan", tool.scan_text("a\n\tb\n", "bad.txt") == tool.scan_text("a\n\tb\n", "bad.txt") and tool.scan_text(clean, "clean.txt")["finding_count"] == 0 and tool.scan_text("a\n\tb\n", "bad.txt")["finding_count"] == 1)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(bad).splitlines()[0].startswith("FOUND: bad.txt (2 findings)") and "bad.txt:2:1 tab_indent x1" in tool.format_report(bad) and "bad.txt:3:3 tab_indent x1" in tool.format_report(bad))
    check("json-roundtrip", json.loads(json.dumps(bad)) == bad)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--allow-tabs", "--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 tab_indent.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="tab-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8", newline="").write(clean)
        badf = os.path.join(tmp, "bad.txt"); open(badf, "w", encoding="utf-8", newline="").write("a\n\tb\n")
        empty = os.path.join(tmp, "empty.txt"); open(empty, "w", encoding="utf-8").write("")
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty, "--strict"])
        check("cli-empty-strict", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([badf])
        check("cli-bad-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "tab_indent x1" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([badf, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        f0 = parsed.get("findings", [{}])[0] if parsed.get("findings") else {}
        check("cli-bad-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 1 and parsed.get("allow_tabs") is False and f0.get("line") == 2 and f0.get("column") == 1 and f0.get("count") == 1 and f0.get("kind") == "tab_indent", (p3.returncode, p3.stdout[:400]))
        p4 = run([badf, "--allow-tabs", "--strict"])
        check("cli-allow-tabs", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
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
