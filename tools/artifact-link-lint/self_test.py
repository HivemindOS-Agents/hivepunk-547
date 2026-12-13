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
    check("fixture-line-count", r["total_lines"] == 13, r["total_lines"])
    check("fixture-link-count", r["link_count"] == 7, r["link_count"])
    check("fixture-finding-count", r["finding_count"] == 3, r["finding_count"])
    kinds = [f["kind"] for f in r["findings"]]
    check("fixture-kinds", kinds == ["no_scheme", "empty_url", "duplicate"], kinds)
    lines = [f["line"] for f in r["findings"]]
    check("fixture-lines", lines == [5, 5, 7], lines)
    check("fixture-duplicate-first-clean", r["findings"][2]["url"] == "https://example.com/a")
    check("fixture-angle-not-flagged", all(f["url"] != "https://example.com/bare" for f in r["findings"]))
    check("fixture-code-skipped", all("in-code" not in f["url"] for f in r["findings"]) and all("in-code" not in l["url"] for l in r["links"]))
    check("fixture-fence-skipped", all("in-fence" not in l["url"] for l in r["links"]))
    check("empty-text", tool.count_text("")["total_lines"] == 0 and tool.count_text("")["finding_count"] == 0)
    check("clean-text", tool.count_text("see [a](https://e.test/x)\n")["finding_count"] == 0)
    check("one-finding-singular", tool.format_report(tool.count_text("[a](nope)\n", filename="f.md")).splitlines()[-1] == "1 finding")
    check("zero-findings-plural", tool.format_report(tool.count_text("[a](https://e.test)\n", filename="f.md")).splitlines()[-1] == "0 findings")
    check("three-findings-plural", tool.format_report(r).splitlines()[-1] == "3 findings")
    check("stateless", tool.count_text(fixture, filename="sample_data.md") == r)
    p = run(["sample_data.md"])
    want = ("FOUND: sample_data.md (7 links, 3 findings)\n"
            "sample_data.md:5:30 no_scheme: link URL has no scheme: example.com/api\n"
            "sample_data.md:5:52 empty_url: link has an empty URL\n"
            "sample_data.md:7:5 duplicate: link URL already seen: https://example.com/a\n"
            "3 findings\n")
    check("cli-exact-output", p.returncode == 0 and p.stdout == want, (p.returncode, p.stdout[:400], want[:400]))
    p = run(["sample_data.md", "--strict"])
    check("cli-strict-exit1", p.returncode == 1, (p.returncode, p.stdout[:200]))
    p = run(["sample_data.md", "--json"])
    check("cli-json", p.returncode == 0 and json.loads(p.stdout)["tool"] == "artifact-link-lint" and json.loads(p.stdout)["finding_count"] == 3, (p.returncode, p.stdout[:200]))
    tmp = tempfile.mkdtemp(prefix="link-test-", dir=HERE)
    try:
        clean = os.path.join(tmp, "clean.md")
        with open(clean, "w", encoding="utf-8") as fh:
            fh.write("just [a](https://e.test/x) and <https://e.test/y>\n")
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
