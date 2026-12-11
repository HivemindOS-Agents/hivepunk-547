#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("markdown_link_lint", os.path.join(HERE, "markdown_link_lint.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "markdown_link_lint.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    tmp = tempfile.mkdtemp(prefix="link-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "present.md"), "w", encoding="utf-8").write("# x\n")
        good_text = "# T\n[Ext](https://example.com) [Loc](present.md) [Anch](#t) [Mail](mailto:a@b.c)\n"
        r = tool.scan_text(good_text, "good.md", base_dir=tmp)
        check("passing-links", r["valid"] is True and r["link_count"] == 4 and [l["kind"] for l in r["links"]] == ["external", "local", "anchor", "external"] and r["links"][1]["exists"] is True, r)
        bad_text = "ok\n[Gone](missing.md)\n[Empty]()\n![Pic](gone.png)\n"
        r2 = tool.scan_text(bad_text, "bad.md", base_dir=tmp)
        check("problems-found", r2["valid"] is False and [e["type"] for e in r2["errors"]] == ["missing_local_target", "empty_target", "missing_local_target"] and r2["links"][3]["image"] is True, r2)
        check("columns", r["links"][0]["line"] == 2 and r["links"][0]["column"] == 1 and r["links"][0]["label"] == "Ext")
        check("fragment-local", tool.scan_text("[x](present.md#sec)\n", "f.md", base_dir=tmp)["valid"] is True)
        check("no-links", tool.scan_text("plain text\n", "p.md")["link_count"] == 0)
        check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: good.md (4 links)"))
        check("format-problems", tool.format_report(r2).splitlines()[0].startswith("PROBLEMS: bad.md (3 links)") and "missing_local_target" in tool.format_report(r2))
        check("json-roundtrip", json.loads(json.dumps(r2)) == r2)
        readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
        help_out = run(["--help"]).stdout
        documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
        real_flags = {"--strict", "--json"}
        ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 markdown_link_lint.py" in readme and "python3 self_test.py" in readme
        check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:300]))
        rs = tool.scan_file(os.path.join(HERE, "sample_data.md"))
        check("sample-file", rs["valid"] is True and rs["link_count"] == 4, rs)
        good = os.path.join(tmp, "good.md"); open(good, "w", encoding="utf-8").write(good_text)
        bad = os.path.join(tmp, "bad.md"); open(bad, "w", encoding="utf-8").write(bad_text)
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p2 = run([bad])
        check("cli-problems-nonstrict-exit0", p2.returncode == 0 and p2.stdout.startswith("PROBLEMS:") and "empty_target" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-problems-strict-json", p3.returncode == 1 and parsed.get("valid") is False and parsed.get("link_count") == 3 and parsed.get("errors", [{}])[0].get("type") == "missing_local_target", (p3.returncode, p3.stdout[:400]))
        p4 = run([os.path.join(tmp, "nope.md"), "--json"])
        parsed4 = json.loads(p4.stdout) if p4.stdout.strip() else {}
        check("cli-missing-file", p4.returncode == 1 and parsed4.get("valid") is False and parsed4.get("errors", [{}])[0].get("type") == "file_not_found", (p4.returncode, p4.stdout[:300]))
        p5 = run(["sample_data.md"])
        check("cli-sample", p5.returncode == 0 and p5.stdout.startswith("OK:"), (p5.returncode, p5.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
