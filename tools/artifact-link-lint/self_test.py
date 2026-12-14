#!/usr/bin/env python3
"""Self-test for artifact-link-lint: run alone, python3 self_test.py, no args, no network."""
import importlib.util, json, os, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("artifact_link_lint", os.path.join(HERE, "artifact_link_lint.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "artifact_link_lint.py")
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
    check("fixture-line-count", r["total_lines"] == 7, r["total_lines"])
    check("fixture-link-count", r["link_count"] == 7, r["link_count"])
    check("fixture-finding-count", r["finding_count"] == 3, r["finding_count"])
    check("fixture-kinds", [f["kind"] for f in r["findings"]] == ["no_scheme", "empty_url", "no_scheme"], r["findings"])
    check("fixture-positions", [(f["line"], f["column"]) for f in r["findings"]] == [(5, 30), (5, 53), (7, 5)], r["findings"])
    check("fixture-no-scheme-5-30", r["findings"][0]["kind"] == "no_scheme" and r["findings"][0]["line"] == 5 and r["findings"][0]["column"] == 30)
    check("fixture-empty-5-53", r["findings"][1]["kind"] == "empty_url" and r["findings"][1]["line"] == 5 and r["findings"][1]["column"] == 53)
    check("empty-text", tool.count_text("")["total_lines"] == 0 and tool.count_text("")["finding_count"] == 0 and tool.count_text("")["link_count"] == 0)
    check("clean-text", tool.count_text("# A\n[x](https://example.com)\n")["finding_count"] == 0)
    check("clean-fragment", tool.count_text("[x](#local)\n")["finding_count"] == 0)
    check("clean-absolute", tool.count_text("[x](/local/path)\n")["finding_count"] == 0)
    check("clean-mailto", tool.count_text("[x](mailto:a@b.c)\n")["finding_count"] == 0)
    check("empty-url", tool.count_text("[x]()\n")["finding_count"] == 1 and tool.count_text("[x]()\n")["findings"][0]["kind"] == "empty_url")
    check("no-scheme", tool.count_text("[x](example.com/page)\n")["findings"][0]["kind"] == "no_scheme")
    check("no-scheme-column", tool.count_text("ab [x](example.com)\n")["findings"][0]["column"] == 4)
    check("image-counted", tool.count_text("![x](https://a.b/i.png)\n")["link_count"] == 1 and tool.count_text("![x](https://a.b/i.png)\n")["finding_count"] == 0)
    check("angle-url", tool.count_text("[x](<https://a.b>)\n")["finding_count"] == 0)
    check("one-finding-singular", tool.format_report(tool.count_text("[x]()\n", filename="f.md")).splitlines()[-1] == "1 finding")
    check("zero-findings-plural", tool.format_report(tool.count_text("[x](https://a.b)\n", filename="f.md")).splitlines()[-1] == "0 findings")
    check("stateless", tool.count_text(fixture, filename="sample_data.md") == r)
    p = run(["sample_data.md"])
    want = ("FOUND: sample_data.md (7 links, 3 findings)\n"
            "sample_data.md:5:30 no_scheme: link URL has no scheme\n"
            "sample_data.md:5:53 empty_url: link URL is empty\n"
            "sample_data.md:7:5 no_scheme: link URL has no scheme\n"
            "3 findings\n")
    check("cli-exact-output", p.returncode == 0 and p.stdout == want, (p.returncode, p.stdout[:400], want[:400]))
    p = run(["sample_data.md", "--strict"])
    check("cli-strict-exit1", p.returncode == 1, (p.returncode, p.stdout[:200]))
    p = run(["sample_data.md", "--json"])
    check("cli-json", p.returncode == 0 and json.loads(p.stdout)["tool"] == "artifact-link-lint" and json.loads(p.stdout)["link_count"] == 7 and json.loads(p.stdout)["finding_count"] == 3, (p.returncode, p.stdout[:200]))
    tmp = tempfile.mkdtemp(prefix="artifact-link-test-", dir=HERE)
    try:
        clean = os.path.join(tmp, "clean.md")
        with open(clean, "w", encoding="utf-8") as fh:
            fh.write("# A\n[x](https://example.com)\n")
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
