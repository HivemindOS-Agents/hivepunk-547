#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("todo_scan", os.path.join(HERE, "todo_scan.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "todo_scan.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = "all done\nnothing here\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-no-markers", r["valid"] is True and r["marker_count"] == 0 and r["markers"] == [], r)
    text = "intro\nTODO: first task\nx FIXME later\nXXX\n"
    r2 = tool.scan_text(text, "a.txt")
    check("markers-found", r2["marker_count"] == 3 and [(m["line"], m["column"], m["marker"]) for m in r2["markers"]] == [(2, 1, "TODO"), (3, 3, "FIXME"), (4, 1, "XXX")], r2)
    check("whole-word-only", tool.scan_text("todo fixme TODOS XXXX\n", "w.txt")["marker_count"] == 0)
    check("two-on-line", tool.scan_text("TODO and FIXME\n", "t.txt")["marker_count"] == 2)
    check("empty-text", tool.scan_text("", "e.txt")["marker_count"] == 0)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 markers)"))
    check("format-found", tool.format_report(r2).splitlines()[0].startswith("FOUND: a.txt (3 markers)") and "a.txt:2:1 TODO TODO: first task" in tool.format_report(r2))
    check("json-roundtrip", json.loads(json.dumps(r2)) == r2)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 todo_scan.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:300]))
    sample = os.path.join(HERE, "sample_data.txt")
    rs = tool.scan_file(sample)
    check("sample-file", rs["valid"] is True and rs["marker_count"] == 2 and [m["marker"] for m in rs["markers"]] == ["TODO", "FIXME"], rs)
    tmp = tempfile.mkdtemp(prefix="todo-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8").write(clean)
        bad = os.path.join(tmp, "bad.txt"); open(bad, "w", encoding="utf-8").write(text)
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([bad])
        check("cli-markers-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "TODO" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-markers-strict-json", p3.returncode == 1 and parsed.get("marker_count") == 3 and parsed.get("strict") is True and parsed.get("markers", [{}])[0].get("marker") == "TODO", (p3.returncode, p3.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("valid") is False and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run(["sample_data.txt"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("FOUND:") and "FIXME" in p5.stdout, (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
