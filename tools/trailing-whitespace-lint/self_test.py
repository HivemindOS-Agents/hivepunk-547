#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("trailing_whitespace", os.path.join(HERE, "trailing_whitespace.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "trailing_whitespace.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = "a\nsecond line\nlast\n"
    r = tool.scan_text(clean, "clean.txt")
    check("passing-clean", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [], r)
    check("clean-internal-tabs-spaces", tool.scan_text("\t indented\ta b\n", "in.txt")["finding_count"] == 0)
    check("empty-text", tool.scan_text("", "e.txt")["finding_count"] == 0 and tool.scan_text("", "e.txt")["valid"] is True)
    check("empty-lines-pass", tool.scan_text("\n\n", "el.txt")["finding_count"] == 0)
    spaces_text = "ab  \ncd \nlast\n"
    r_sp = tool.scan_text(spaces_text, "spaces.txt")
    got_sp = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_sp["findings"]]
    check("findings-trailing-spaces", r_sp["valid"] is False and got_sp == [(1, 3, 2, "trailing_whitespace"), (2, 3, 1, "trailing_whitespace")], r_sp)
    tabs_text = "ab\t\ncd\t\t\nlast\n"
    r_tab = tool.scan_text(tabs_text, "tabs.txt")
    got_tab = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_tab["findings"]]
    check("findings-trailing-tabs", got_tab == [(1, 3, 1, "trailing_whitespace"), (2, 3, 2, "trailing_whitespace")], r_tab)
    mixed_text = "ab \t \ncd\n"
    r_mix = tool.scan_text(mixed_text, "mixed.txt")
    got_mix = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_mix["findings"]]
    check("findings-mixed", got_mix == [(1, 3, 3, "trailing_whitespace")], r_mix)
    check("allow-tabs-passes-tabs-only", tool.scan_text(tabs_text, "at.txt", allow_tabs=True)["finding_count"] == 0 and tool.scan_text(tabs_text, "at.txt", allow_tabs=True)["valid"] is True)
    check("allow-tabs-still-reports-spaces", [(f["line"], f["count"]) for f in tool.scan_text(spaces_text, "as.txt", allow_tabs=True)["findings"]] == [(1, 2), (2, 1)])
    check("allow-tabs-still-reports-mixed", [(f["line"], f["column"], f["count"]) for f in tool.scan_text(mixed_text, "am.txt", allow_tabs=True)["findings"]] == [(1, 3, 3)])
    check("whitespace-only-line", [(f["line"], f["column"], f["count"]) for f in tool.scan_text("ok\n   \nend\n", "wo.txt")["findings"]] == [(2, 1, 3)])
    check("whitespace-only-tabs-allow", tool.scan_text("ok\n\t\nend\n", "wo2.txt", allow_tabs=True)["finding_count"] == 0)
    check("no-final-newline-trailing", [(f["line"], f["column"], f["count"]) for f in tool.scan_text("ab ", "nf.txt")["findings"]] == [(1, 3, 1)])
    check("crlf-trailing-before-cr", [(f["line"], f["column"], f["count"]) for f in tool.scan_text("ab  \r\ncd\r\n", "crlf.txt")["findings"]] == [(1, 3, 2)])
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(r_sp).splitlines()[0].startswith("FOUND: spaces.txt (2 findings)") and "spaces.txt:1:3 trailing_whitespace x2" in tool.format_report(r_sp))
    check("json-roundtrip", json.loads(json.dumps(r_mix)) == r_mix and json.loads(json.dumps(r_mix))["findings"][0]["allow_tabs"] is False)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--allow-tabs", "--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 trailing_whitespace.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    sample_text = open(os.path.join(HERE, "sample_data.txt"), encoding="utf-8").read()
    check("sample-clean-text", sample_text != "" and all(not line.endswith((" ", "\t")) for line in sample_text.splitlines()))
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="tw-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "w", newline="", encoding="utf-8").write(clean)
        bad_space = os.path.join(tmp, "bad_space.txt"); open(bad_space, "w", newline="", encoding="utf-8").write(spaces_text)
        bad_tab = os.path.join(tmp, "bad_tab.txt"); open(bad_tab, "w", newline="", encoding="utf-8").write(tabs_text)
        bad_mixed = os.path.join(tmp, "bad_mixed.txt"); open(bad_mixed, "w", newline="", encoding="utf-8").write(mixed_text)
        empty = os.path.join(tmp, "empty.txt"); open(empty, "w", newline="", encoding="utf-8").write("")
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty, "--strict"])
        check("cli-empty-strict", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([bad_space])
        check("cli-spaces-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "trailing_whitespace x2" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad_mixed, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        f0 = parsed.get("findings", [{}])[0] if parsed.get("findings") else {}
        check("cli-mixed-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 1 and parsed.get("strict") is True and parsed.get("allow_tabs") is False and f0.get("kind") == "trailing_whitespace" and f0.get("line") == 1 and f0.get("column") == 3 and f0.get("count") == 3, (p3.returncode, p3.stdout[:400]))
        p4 = run([bad_tab, "--allow-tabs", "--strict"])
        check("cli-allow-tabs", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
        p4b = run([bad_space, "--allow-tabs", "--strict"])
        check("cli-allow-tabs-still-spaces", p4b.returncode == 1 and "trailing_whitespace" in p4b.stdout, (p4b.returncode, p4b.stdout))
        p4c = run([bad_mixed, "--allow-tabs", "--strict"])
        check("cli-allow-tabs-still-mixed", p4c.returncode == 1 and "trailing_whitespace x3" in p4c.stdout, (p4c.returncode, p4c.stdout))
        p4d = run([bad_tab, "--strict"])
        check("cli-tabs-strict", p4d.returncode == 1 and "trailing_whitespace x2" in p4d.stdout, (p4d.returncode, p4d.stdout))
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
