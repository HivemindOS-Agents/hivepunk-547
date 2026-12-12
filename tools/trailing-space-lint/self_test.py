#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("trailing_space", os.path.join(HERE, "trailing_space.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "trailing_space.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    good = "clean one\nclean two\ninternal  double  spaces ok\n"
    r = tool.count_text(good, "t.txt")
    check("clean", r["valid"] is True and r["finding_count"] == 0 and r["total_lines"] == 3, r)
    bad = "clean\ntwo spaces  \none tab\t\nmixed \t \n"
    b = tool.count_text(bad, "bad.txt")
    check("flagged-count", b["finding_count"] == 3 and b["total_lines"] == 4, b)
    check("flagged-lines-cols-counts", [(f["line"], f["column"], f["count"]) for f in b["findings"]] == [(2, 11, 2), (3, 8, 1), (4, 6, 3)], b["findings"])
    check("flagged-fields", all(f["kind"] == "trailing_space" and f["file"] == "bad.txt" for f in b["findings"]), b["findings"])
    check("found-values", [f["found"] for f in b["findings"]] == ["  ", "\t", " \t "], b["findings"])
    ws = tool.count_text("ok\n   \nend\n", "ws.txt")
    check("whitespace-only-line", ws["finding_count"] == 1 and ws["findings"][0]["line"] == 2 and ws["findings"][0]["column"] == 1 and ws["findings"][0]["count"] == 3, ws)
    check("empty-text", tool.count_text("", "e.txt")["total_lines"] == 0 and tool.count_text("", "e.txt")["finding_count"] == 0)
    check("no-trailing-newline-clean", tool.count_text("clean", "n.txt")["finding_count"] == 0 and tool.count_text("x ", "n.txt")["findings"][0]["column"] == 2)
    check("stateless-rescan", tool.count_text(bad, "bad.txt") == tool.count_text(bad, "bad.txt") and tool.count_text(good, "t.txt")["finding_count"] == 0)
    check("scan-alias", tool.scan(os.path.join(HERE, "sample_data.txt")) == tool.scan_file(os.path.join(HERE, "sample_data.txt")))
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: t.txt (3 lines, 0 findings)"))
    check("format-found", "trailing_space x2" in tool.format_report(b) and "bad.txt:2:11" in tool.format_report(b))
    check("json-roundtrip", json.loads(json.dumps(b)) == b)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--json", "--strict"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 trailing_space.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["total_lines"] == 3 and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="trailing-test-", dir=HERE)
    try:
        g = os.path.join(tmp, "good.txt"); open(g, "w", encoding="utf-8", newline="").write(good)
        bd = os.path.join(tmp, "bad.txt"); open(bd, "w", encoding="utf-8", newline="").write(bad)
        emp = os.path.join(tmp, "empty.txt"); open(emp, "w", encoding="utf-8").write("")
        p1 = run([g])
        check("cli-good", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([emp])
        check("cli-empty", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([bd, "--json"])
        parsed = json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-bad-nonstrict-exit0", p2.returncode == 0 and parsed.get("finding_count") == 3, (p2.returncode, p2.stdout[:400]))
        p3 = run([bd, "--strict", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-bad-strict-json", p3.returncode == 1 and parsed3.get("strict") is True and parsed3.get("findings", [{}])[0].get("column") == 11 and parsed3.get("findings", [{}])[0].get("count") == 2, (p3.returncode, p3.stdout[:400]))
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
