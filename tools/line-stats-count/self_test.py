#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("line_stats", os.path.join(HERE, "line_stats.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "line_stats.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    text = "alpha beta\n\ngamma\ndelta epsilon zeta\n"
    r = tool.count_text(text, "t.txt")
    check("totals", r["total_lines"] == 4 and r["blank_lines"] == 1 and r["nonblank_lines"] == 3 and r["total_chars"] == 33 and r["longest_line_length"] == 18 and r["average_line_length"] == 8.25, r)
    check("trailing-newline-no-extra", tool.count_text("a\n", "a.txt")["total_lines"] == 1 and tool.count_text("a", "a.txt")["total_lines"] == 1)
    e = tool.count_text("", "e.txt")
    check("empty-text", e["total_lines"] == 0 and e["blank_lines"] == 0 and e["nonblank_lines"] == 0 and e["total_chars"] == 0 and e["longest_line_length"] == 0 and e["average_line_length"] == 0.0, e)
    check("whitespace-blank", tool.count_text("  \n\t\nx\n", "w.txt")["blank_lines"] == 2)
    check("blank-only", tool.count_text("\n\n", "b.txt")["total_lines"] == 2 and tool.count_text("\n\n", "b.txt")["nonblank_lines"] == 0)
    check("stateless-rescan", tool.count_text(text, "t.txt") == tool.count_text(text, "t.txt") and tool.count_text("", "e.txt")["total_lines"] == 0)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: t.txt (4 lines, 1 blank, 3 non-blank)"))
    check("format-found", "chars: 33" in tool.format_report(r) and "longest_line_length: 18" in tool.format_report(r))
    check("json-roundtrip", json.loads(json.dumps(r)) == r)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 line_stats.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["total_lines"] == 4 and rs["blank_lines"] == 1 and rs["nonblank_lines"] == 3 and rs["total_chars"] == 33 and rs["longest_line_length"] == 18, rs)
    tmp = tempfile.mkdtemp(prefix="line-stats-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8", newline="").write(text)
        empty = os.path.join(tmp, "empty.txt"); open(empty, "w", encoding="utf-8").write("")
        p1 = run([good])
        check("cli-good", p1.returncode == 0 and p1.stdout.startswith("OK:") and "chars: 33" in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty])
        check("cli-empty", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([good, "--json"])
        parsed = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json", p2.returncode == 0 and parsed.get("total_lines") == 4 and parsed.get("blank_lines") == 1 and parsed.get("average_line_length") == 8.25, (p2.returncode, p2.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run(["sample_data.txt"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("OK:"), (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as ex:
    print("FAIL: exception %r" % ex); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
