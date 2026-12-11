#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("heading_outline", os.path.join(HERE, "heading_outline.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "heading_outline.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
GOOD = "# Title\n\n## Section\n\n### Sub\n\n## Again\n"
FENCE = "`" * 3
try:
    r = tool.scan_text(GOOD, "good.md")
    check("passing", r["valid"] is True and r["heading_count"] == 4 and [h["level"] for h in r["headings"]] == [1, 2, 3, 2] and r["errors"] == [], r)
    check("trailing-hashes", tool.scan_text("# Title ##\n", "x.md")["headings"][0]["text"] == "Title")
    fenced = "# Real\n\n" + FENCE + "\n# Fake\n" + FENCE + "\n\n## Also real\n"
    rf = tool.scan_text(fenced, "fence.md")
    check("fenced-ignored", [h["text"] for h in rf["headings"]] == ["Real", "Also real"], rf)
    tilde = "# Real\n~~~\n# Fake\n~~~\n## Also\n"
    check("tilde-fence-ignored", [h["text"] for h in tool.scan_text(tilde, "t.md")["headings"]] == ["Real", "Also"])
    r2 = tool.scan_text("# Top\n\n### Deep\n", "jump.md")
    check("skipped-level", r2["valid"] is False and len(r2["errors"]) == 1 and r2["errors"][0]["type"] == "skipped_level" and r2["errors"][0]["line"] == 3, r2)
    r3 = tool.scan_text("# Top\n## \n## Ok\n", "empty.md")
    check("empty-heading", r3["valid"] is False and any(e["type"] == "empty_heading" and e["line"] == 2 for e in r3["errors"]), r3)
    r4 = tool.scan_text("no headings here\n", "none.md")
    check("no-headings", r4["valid"] is False and r4["heading_count"] == 0 and r4["errors"] == [], r4)
    check("decreasing-ok", tool.scan_text("# A\n## B\n# C\n", "d.md")["valid"] is True)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: good.md"))
    check("format-problems", tool.format_report(r2).splitlines()[0].startswith("PROBLEMS: jump.md") and "ERROR: jump.md:3: skipped_level:" in tool.format_report(r2))
    check("json-roundtrip", json.loads(json.dumps(r2)) == r2)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 heading_outline.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:300]))
    sample = os.path.join(HERE, "sample_data.md")
    check("sample-file", tool.scan_file(sample)["valid"] is True, tool.scan_file(sample))
    tmp = tempfile.mkdtemp(prefix="ho-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.md"); open(good, "w", encoding="utf-8").write(GOOD)
        jump = os.path.join(tmp, "jump.md"); open(jump, "w", encoding="utf-8").write("# Top\n\n### Deep\n")
        p1 = run([good, "--strict"])
        check("cli-passing-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([jump])
        check("cli-jump-nonstrict-exit0", p2.returncode == 0 and "skipped_level" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([jump, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-jump-strict-json", p3.returncode == 1 and parsed.get("valid") is False and parsed.get("strict") is True and parsed.get("errors", [{}])[0].get("type") == "skipped_level", (p3.returncode, p3.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.md"), "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run(["sample_data.md", "--strict"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("OK:"), (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
