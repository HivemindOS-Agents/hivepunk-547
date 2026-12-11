#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("crlf", os.path.join(HERE, "crlf.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "crlf.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = "a\nb\nlast\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-clean-lf", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [], r)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0 and tool.scan_text("", "e.txt")["valid"] is True)
    check("no-ending-clean", tool.scan_text("abc", "n.txt")["finding_count"] == 0)
    crlf_text = "a\r\nbb\r\nlast\r\n"
    r_crlf = tool.scan_text(crlf_text, "crlf.txt")
    got_c = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_crlf["findings"]]
    check("findings-crlf", r_crlf["valid"] is False and got_c == [(1, 2, 2, "crlf_line_ending"), (2, 3, 2, "crlf_line_ending"), (3, 5, 2, "crlf_line_ending")], r_crlf)
    cr_text = "a\rbb\rlast\r"
    r_cr = tool.scan_text(cr_text, "cr.txt")
    got_r = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_cr["findings"]]
    check("findings-cr", r_cr["valid"] is False and got_r == [(1, 2, 1, "cr_line_ending"), (2, 3, 1, "cr_line_ending"), (3, 5, 1, "cr_line_ending")], r_cr)
    mixed = "a\nb\r\nc\rd\n"
    r_mixed = tool.scan_text(mixed, "mixed.txt")
    got_m = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_mixed["findings"]]
    check("findings-mixed", got_m == [(2, 2, 2, "crlf_line_ending"), (3, 2, 1, "cr_line_ending")], r_mixed)
    check("allow-crlf-passes-crlf", tool.scan_text(crlf_text, "ac.txt", allow_crlf=True)["finding_count"] == 0)
    check("allow-cr-passes-cr", tool.scan_text(cr_text, "ar.txt", allow_cr=True)["finding_count"] == 0)
    check("allow-crlf-still-reports-cr", [(f["kind"]) for f in tool.scan_text(mixed, "ac2.txt", allow_crlf=True)["findings"]] == ["cr_line_ending"])
    check("allow-cr-still-reports-crlf", [(f["kind"]) for f in tool.scan_text(mixed, "ar2.txt", allow_cr=True)["findings"]] == ["crlf_line_ending"])
    check("allow-both-passes-mixed", tool.scan_text(mixed, "ab.txt", allow_crlf=True, allow_cr=True)["finding_count"] == 0)
    check("crlf-at-eof", [(f["line"], f["column"], f["count"]) for f in tool.scan_text("\r\n", "eof.txt")["findings"]] == [(1, 1, 2)])
    check("cr-at-eof", [(f["line"], f["column"], f["count"]) for f in tool.scan_text("\r", "eof2.txt")["findings"]] == [(1, 1, 1)])
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(r_crlf).splitlines()[0].startswith("FOUND: crlf.txt (3 findings)") and "crlf.txt:1:2 crlf_line_ending x2" in tool.format_report(r_crlf) and "cr.txt:2:3 cr_line_ending x1" in tool.format_report(r_cr))
    check("json-roundtrip", json.loads(json.dumps(r_mixed)) == r_mixed)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--allow-crlf", "--allow-cr", "--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 crlf.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    sample_text = open(os.path.join(HERE, "sample_data.txt"), newline="", encoding="utf-8").read()
    check("sample-lf-only", "\r" not in sample_text and "\n" in sample_text and sample_text != "")
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="crlf-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", newline="", encoding="utf-8").write(clean)
        bad_crlf = os.path.join(tmp, "bad_crlf.txt"); open(bad_crlf, "w", newline="", encoding="utf-8").write(crlf_text)
        bad_mixed = os.path.join(tmp, "bad_mixed.txt"); open(bad_mixed, "w", newline="", encoding="utf-8").write(mixed)
        empty = os.path.join(tmp, "empty.txt"); open(empty, "w", newline="", encoding="utf-8").write("")
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty, "--strict"])
        check("cli-empty-strict", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([bad_crlf])
        check("cli-crlf-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "crlf_line_ending" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad_mixed, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-mixed-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 2 and parsed.get("strict") is True and parsed.get("allow_crlf") is False and parsed.get("allow_cr") is False and parsed.get("findings", [{}])[0].get("kind") == "crlf_line_ending" and parsed.get("findings", [{}])[1].get("kind") == "cr_line_ending", (p3.returncode, p3.stdout[:400]))
        p4 = run([bad_crlf, "--allow-crlf", "--strict"])
        check("cli-allow-crlf", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
        p4b = run([bad_mixed, "--allow-crlf", "--strict"])
        check("cli-allow-crlf-still-cr", p4b.returncode == 1 and "cr_line_ending" in p4b.stdout, (p4b.returncode, p4b.stdout))
        p4c = run([bad_mixed, "--allow-cr", "--strict"])
        check("cli-allow-cr-still-crlf", p4c.returncode == 1 and "crlf_line_ending" in p4c.stdout, (p4c.returncode, p4c.stdout))
        p4d = run([bad_mixed, "--allow-crlf", "--allow-cr", "--strict"])
        check("cli-allow-both", p4d.returncode == 0 and p4d.stdout.startswith("OK:"), (p4d.returncode, p4d.stdout))
        p5 = run([os.path.join(tmp, "nope.txt"), "--json"])
        parsed5 = json.loads(p5.stdout) if p5.stdout.strip() else {}
        check("cli-missing-file", p5.returncode == 1 and parsed5.get("valid") is False and parsed5.get("errors", [{}])[0].get("type") == "file_not_found", (p5.returncode, p5.stdout[:300]))
        p6 = run(["sample_data.txt"])
        check("cli-sample", p6.returncode == 0 and p6.stdout.startswith("OK:"), (p6.returncode, p6.stdout))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
