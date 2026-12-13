#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("trailing_space", os.path.join(HERE, "trailing_space.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "trailing_space.py")
SAMPLE = os.path.join(HERE, "sample_data.txt")
FIXTURE_IN = os.path.join(HERE, "app", "fixtures", "sample", "input.txt")
FIXTURE_OUT = os.path.join(HERE, "app", "fixtures", "sample", "cli.out")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    r = tool.count_text("a\nb \t\nc\n", filename="t.txt")
    check("api-fields", r["finding_count"] == 1 and r["findings"][0]["line"] == 2 and r["findings"][0]["column"] == 2 and r["findings"][0]["count"] == 2 and r["findings"][0]["kind"] == "trailing_space", r)
    check("api-empty", tool.count_text("")["total_lines"] == 0 and tool.count_text("")["finding_count"] == 0)
    check("api-ws-only-line", tool.count_text("   \n")["findings"][0]["column"] == 1)
    check("api-stateless", tool.count_text("x \n") == tool.count_text("x \n"))
    check("api-format", tool.format_report(tool.count_text("x \n", filename="f.txt")).splitlines()[0] == "FOUND: f.txt (1 lines, 1 findings)")
    p = run([SAMPLE])
    check("cli-sample", p.returncode == 0 and p.stdout.startswith("OK:"), (p.returncode, p.stdout[:200]))
    p = run([FIXTURE_IN])
    want = open(FIXTURE_OUT, encoding="utf-8").read()
    got = p.stdout.replace(FIXTURE_IN, "input.txt")
    check("cli-fixture-matches-app-output", p.returncode == 0 and got == want, (p.returncode, got[:300], want[:300]))
    p = run(["--strict", SAMPLE])
    check("cli-good-strict-exit0", p.returncode == 0, (p.returncode, p.stdout[:200]))
    p = run([SAMPLE, "--json"])
    check("cli-json", p.returncode == 0 and json.loads(p.stdout)["tool"] == "trailing-space-lint", (p.returncode, p.stdout[:200]))
    tmp = tempfile.mkdtemp(prefix="trail-test-", dir=HERE)
    try:
        bad = os.path.join(tmp, "bad.txt")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("ok\nbad \n")
        p = run([bad])
        check("cli-bad-nonstrict-exit0", p.returncode == 0 and p.stdout.startswith("FOUND:"), (p.returncode, p.stdout[:200]))
        p = run([bad, "--strict"])
        check("cli-bad-strict-exit1", p.returncode == 1, (p.returncode, p.stdout[:200]))
        p = run([bad, "--strict", "--json"])
        check("cli-bad-strict-json", p.returncode == 1 and json.loads(p.stdout)["finding_count"] == 1, (p.returncode, p.stdout[:200]))
        p = run([os.path.join(tmp, "nope.txt")])
        check("cli-missing-file", p.returncode == 1 and "file_not_found" in p.stdout, (p.returncode, p.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as ex:
    print("FAIL: exception %r" % ex); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
