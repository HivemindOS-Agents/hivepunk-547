#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mixed_indentation", os.path.join(HERE, "mixed_indentation.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "mixed_indentation.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    spaces_clean = "top\n    indented\n        deeper\nlast\n"
    tabs_clean = "top\n\tindented\n\t\tdeeper\nlast\n"
    r_spaces = tool.scan_text(spaces_clean, "spaces.txt")
    check("passing-clean-spaces-only", r_spaces["valid"] is True and r_spaces["finding_count"] == 0 and r_spaces["findings"] == [], r_spaces)
    r_tabs = tool.scan_text(tabs_clean, "tabs.txt")
    check("passing-clean-tabs-only", r_tabs["valid"] is True and r_tabs["finding_count"] == 0 and r_tabs["findings"] == [], r_tabs)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0)
    check("no-indentation", tool.scan_text("a\nb\n", "n.txt")["finding_count"] == 0)
    text = "top\n \tmixed-a\n\t mixed-b\n  \t mixed-c\nclean\n"
    r2 = tool.scan_text(text, "a.txt")
    got = [(f["line"], f["column"], f["count"], f["kind"], f["tabs"], f["spaces"]) for f in r2["findings"]]
    check("findings-mixed-indentation", r2["valid"] is False and r2["finding_count"] == 3 and got == [(2, 2, 2, "mixed_indentation", 1, 1), (3, 2, 2, "mixed_indentation", 1, 1), (4, 3, 4, "mixed_indentation", 1, 3)], r2)
    check("non-leading-tabs-pass", tool.scan_text("a\tb\n  x\ty\n\tz\t\n", "nl.txt")["finding_count"] == 0)
    check("whitespace-only-skipped", tool.scan_text("a\n \t \n\t b\n", "w.txt")["finding_count"] == 1)
    check("single-leading-space-then-tab-count", [(f["count"], f["tabs"], f["spaces"]) for f in tool.scan_text(" \tx\n", "c.txt")["findings"]] == [(2, 1, 1)])
    check("format-ok", tool.format_report(r_spaces).splitlines()[0].startswith("OK: spaces.txt (0 findings)"))
    check("format-found", tool.format_report(r2).splitlines()[0].startswith("FOUND: a.txt (3 findings)") and "a.txt:2:2 mixed_indentation x2 tabs=1 spaces=1" in tool.format_report(r2))
    check("json-roundtrip", json.loads(json.dumps(r2)) == r2)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 mixed_indentation.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    sample_text = open(os.path.join(HERE, "sample_data.txt"), encoding="utf-8").read()
    check("sample-spaces-only", "\t" not in sample_text)
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="mixedindent-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8").write(spaces_clean)
        goodt = os.path.join(tmp, "goodt.txt"); open(goodt, "w", encoding="utf-8").write(tabs_clean)
        bad = os.path.join(tmp, "bad.txt"); open(bad, "w", encoding="utf-8").write(text)
        p1 = run([good, "--strict"])
        check("cli-clean-spaces-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1b = run([goodt, "--strict"])
        check("cli-clean-tabs-strict", p1b.returncode == 0 and p1b.stdout.startswith("OK:"), (p1b.returncode, p1b.stdout))
        p2 = run([bad])
        check("cli-findings-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "mixed_indentation" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-findings-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 3 and parsed.get("strict") is True and parsed.get("findings", [{}])[0].get("kind") == "mixed_indentation" and parsed.get("findings", [{}])[0].get("column") == 2 and parsed.get("findings", [{}])[0].get("count") == 2, (p3.returncode, p3.stdout[:400]))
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
