#!/usr/bin/env python3
"""Self-test for fence-close-lint: run alone, python3 self_test.py, no args, no network."""
import importlib.util, json, os, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fence_close_lint", os.path.join(HERE, "fence_close_lint.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "fence_close_lint.py")
SAMPLE = os.path.join(HERE, "sample_data.md")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    fixture = open(SAMPLE, encoding="utf-8").read()
    r = tool.count_text(fixture, filename="sample_data.md")
    check("fixture-line-count", r["total_lines"] == 9, r["total_lines"])
    check("fixture-fence-count", r["fence_count"] == 2, r["fence_count"])
    check("fixture-finding-count", r["finding_count"] == 1, r["finding_count"])
    check("fixture-kinds", [f["kind"] for f in r["findings"]] == ["unclosed_fence"], r["findings"])
    check("fixture-lines", [f["line"] for f in r["findings"]] == [8], r["findings"])
    check("fixture-first-closed", all(f["line"] != 4 for f in r["findings"]))
    check("empty-text", tool.count_text("")["total_lines"] == 0 and tool.count_text("")["finding_count"] == 0)
    check("clean-text", tool.count_text("# A\n~~~\ncode\n~~~\n")["finding_count"] == 0)
    check("closed-backtick", tool.count_text("```\nx\n```\n")["finding_count"] == 0)
    check("mismatched-not-closed", tool.count_text("~~~\n```\n")["finding_count"] == 1)
    check("two-unclosed-impossible-one", tool.count_text("~~~\n```\n~~~\n```\n")["finding_count"] == 1)
    check("one-finding-singular", tool.format_report(tool.count_text("~~~\n", filename="f.md")).splitlines()[-1] == "1 finding")
    check("zero-findings-plural", tool.format_report(tool.count_text("# A\n", filename="f.md")).splitlines()[-1] == "0 findings")
    check("stateless", tool.count_text(fixture, filename="sample_data.md") == r)
    p = run(["sample_data.md"])
    want = ("FOUND: sample_data.md (2 fences, 1 finding)\n"
            "sample_data.md:8:1 unclosed_fence: fenced code block opened here is never closed\n"
            "1 finding\n")
    check("cli-exact-output", p.returncode == 0 and p.stdout == want, (p.returncode, p.stdout[:400], want[:400]))
    p = run(["sample_data.md", "--strict"])
    check("cli-strict-exit1", p.returncode == 1, (p.returncode, p.stdout[:200]))
    p = run(["sample_data.md", "--json"])
    check("cli-json", p.returncode == 0 and json.loads(p.stdout)["tool"] == "fence-close-lint" and json.loads(p.stdout)["finding_count"] == 1, (p.returncode, p.stdout[:200]))
    tmp = tempfile.mkdtemp(prefix="fence-test-", dir=HERE)
    try:
        clean = os.path.join(tmp, "clean.md")
        with open(clean, "w", encoding="utf-8") as fh:
            fh.write("# A\n~~~\ncode\n~~~\n")
        p = run([clean])
        check("cli-clean-exit0", p.returncode == 0 and p.stdout.startswith("OK:") and p.stdout.rstrip().endswith("0 findings"), (p.returncode, p.stdout[:200]))
        p = run([os.path.join(tmp, "nope.md")])
        check("cli-missing-file", p.returncode == 1 and "file_not_found" in p.stdout and p.stdout.rstrip().endswith("0 findings"), (p.returncode, p.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as ex:
    print("FAIL: exception %r" % ex); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
