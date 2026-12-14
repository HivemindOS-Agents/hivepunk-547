#!/usr/bin/env python3
"""Self-test for consecutive-blank-lint: run alone, python3 self_test.py, no args, no network."""
import importlib.util, json, os, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("consecutive_blank_lint", os.path.join(HERE, "consecutive_blank_lint.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "consecutive_blank_lint.py")
SAMPLE = os.path.join(HERE, "sample_data.md")
BT = chr(96) * 3
TL = "~" * 3
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    fixture = open(SAMPLE, encoding="utf-8").read()
    r = tool.count_text(fixture, filename="sample_data.md")
    check("fixture-line-count", r["total_lines"] == 10, r["total_lines"])
    check("fixture-finding-count", r["finding_count"] == 3, r["finding_count"])
    check("fixture-kinds", [f["kind"] for f in r["findings"]] == ["consecutive_blank_line"] * 3, r["findings"])
    check("fixture-lines", [(f["line"], f["column"]) for f in r["findings"]] == [(5, 1), (8, 1), (9, 1)], r["findings"])
    check("fixture-blank-count", r["blank_line_count"] == 6, r["blank_line_count"])
    check("empty-text", tool.count_text("")["total_lines"] == 0 and tool.count_text("")["finding_count"] == 0)
    check("clean-single-blanks", tool.count_text("# A\n\nText.\n\nMore.\n")["finding_count"] == 0)
    check("clean-no-blanks", tool.count_text("a\nb\n")["finding_count"] == 0)
    check("double-blank", tool.count_text("a\n\n\nb\n")["finding_count"] == 1)
    check("triple-blank-two-findings", tool.count_text("a\n\n\n\nb\n")["finding_count"] == 2)
    check("triple-blank-lines", [f["line"] for f in tool.count_text("a\n\n\n\nb\n")["findings"]] == [3, 4])
    check("leading-double-blank", [f["line"] for f in tool.count_text("\n\na\n")["findings"]] == [2])
    check("trailing-double-blank", tool.count_text("a\n\n\n")["finding_count"] == 1)
    check("whitespace-blank-counts", tool.count_text("a\n  \n \nb\n")["finding_count"] == 1)
    check("maximum-two-allows-pair", tool.count_text("a\n\n\nb\n", maximum=2)["finding_count"] == 0)
    check("maximum-two-flags-triple", tool.count_text("a\n\n\n\nb\n", maximum=2)["finding_count"] == 1)
    check("fence-backtick-exempt", tool.count_text("a\n" + BT + "\n\n\n" + BT + "\nb\n")["finding_count"] == 0)
    check("fence-tilde-exempt", tool.count_text("a\n" + TL + "\n\n\n" + TL + "\nb\n")["finding_count"] == 0)
    check("after-fence-run-restarts", tool.count_text("a\n" + BT + "\n\n\n" + BT + "\n\n\nb\n")["finding_count"] == 1)
    check("one-finding-singular", tool.format_report(tool.count_text("a\n\n\nb\n", filename="f.md")).splitlines()[-1] == "1 finding")
    check("zero-findings-plural", tool.format_report(tool.count_text("a\nb\n", filename="f.md")).splitlines()[-1] == "0 findings")
    check("stateless", tool.count_text(fixture, filename="sample_data.md") == r)
    p = run(["sample_data.md"])
    want = ("FOUND: sample_data.md (10 lines, 3 findings)\n"
            "sample_data.md:5:1 consecutive_blank_line: more than one consecutive blank line\n"
            "sample_data.md:8:1 consecutive_blank_line: more than one consecutive blank line\n"
            "sample_data.md:9:1 consecutive_blank_line: more than one consecutive blank line\n"
            "3 findings\n")
    check("cli-exact-output", p.returncode == 0 and p.stdout == want, (p.returncode, p.stdout[:400], want[:400]))
    p = run(["sample_data.md", "--strict"])
    check("cli-strict-exit1", p.returncode == 1, (p.returncode, p.stdout[:200]))
    p = run(["sample_data.md", "--json"])
    check("cli-json", p.returncode == 0 and json.loads(p.stdout)["tool"] == "consecutive-blank-lint" and json.loads(p.stdout)["finding_count"] == 3 and json.loads(p.stdout)["total_lines"] == 10, (p.returncode, p.stdout[:200]))
    tmp = tempfile.mkdtemp(prefix="consecutive-blank-test-", dir=HERE)
    try:
        clean = os.path.join(tmp, "clean.md")
        with open(clean, "w", encoding="utf-8") as fh:
            fh.write("# A\n\nText.\n")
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
