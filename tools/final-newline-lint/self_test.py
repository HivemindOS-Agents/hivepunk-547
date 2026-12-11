#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("final_newline", os.path.join(HERE, "final_newline.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "final_newline.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = "a\nb\nlast\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-clean", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [], r)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0 and tool.scan_text("", "e.txt")["valid"] is True)
    check("single-line-clean", tool.scan_text("only\n", "s.txt")["finding_count"] == 0)
    check("blank-line-inside-passes", tool.scan_text("a\n\nb\n", "i.txt")["finding_count"] == 0)
    r_missing = tool.scan_text("a\nb", "m.txt")
    got_m = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_missing["findings"]]
    check("findings-missing-final-newline", r_missing["valid"] is False and got_m == [(2, 2, 1, "no_final_newline")], r_missing)
    check("missing-single-line", [(f["line"], f["column"], f["count"]) for f in tool.scan_text("abc", "one.txt")["findings"]] == [(1, 4, 1)])
    r_extra = tool.scan_text("a\n\n", "x.txt")
    got_x = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_extra["findings"]]
    check("findings-extra-trailing", r_extra["valid"] is False and got_x == [(2, 1, 1, "extra_trailing_blank_lines")], r_extra)
    check("extra-two", [(f["line"], f["column"], f["count"], f["kind"]) for f in tool.scan_text("a\n\n\n", "x2.txt")["findings"]] == [(2, 1, 2, "extra_trailing_blank_lines")])
    check("extra-whitespace-blank", [(f["line"], f["count"]) for f in tool.scan_text("a\n  \n", "w.txt")["findings"]] == [(2, 1)])
    check("allow-extra-passes", tool.scan_text("a\n\n\n", "ae.txt", allow_extra=True)["finding_count"] == 0)
    check("allow-extra-still-reports-missing", [(f["kind"]) for f in tool.scan_text("a\nb", "am.txt", allow_extra=True)["findings"]] == ["no_final_newline"])
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(r_extra).splitlines()[0].startswith("FOUND: x.txt (1 findings)") and "x.txt:2:1 extra_trailing_blank_lines x1" in tool.format_report(r_extra) and "m.txt:2:2 no_final_newline x1" in tool.format_report(r_missing))
    check("json-roundtrip", json.loads(json.dumps(r_extra)) == r_extra)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--allow-extra", "--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 final_newline.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    sample_text = open(os.path.join(HERE, "sample_data.txt"), encoding="utf-8").read()
    check("sample-exactly-one-newline", sample_text.endswith("\n") and not sample_text.endswith("\n\n") and sample_text != "")
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="finalnewline-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", encoding="utf-8").write(clean)
        bad_missing = os.path.join(tmp, "missing.txt"); open(bad_missing, "w", encoding="utf-8").write("a\nb")
        bad_extra = os.path.join(tmp, "extra.txt"); open(bad_extra, "w", encoding="utf-8").write("a\n\n\n")
        empty = os.path.join(tmp, "empty.txt"); open(empty, "w", encoding="utf-8").write("")
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty, "--strict"])
        check("cli-empty-strict", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([bad_missing])
        check("cli-missing-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "no_final_newline" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad_extra, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-extra-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 1 and parsed.get("strict") is True and parsed.get("allow_extra") is False and parsed.get("findings", [{}])[0].get("kind") == "extra_trailing_blank_lines" and parsed.get("findings", [{}])[0].get("count") == 2 and parsed.get("findings", [{}])[0].get("line") == 2, (p3.returncode, p3.stdout[:400]))
        p4 = run([bad_extra, "--allow-extra", "--strict"])
        check("cli-allow-extra", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
        p4b = run([bad_missing, "--allow-extra", "--strict"])
        check("cli-allow-extra-still-missing", p4b.returncode == 1 and "no_final_newline" in p4b.stdout, (p4b.returncode, p4b.stdout))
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
