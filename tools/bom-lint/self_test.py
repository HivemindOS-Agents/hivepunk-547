#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("bom", os.path.join(HERE, "bom.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "bom.py")
BOM = b"\xef\xbb\xbf"
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
try:
    clean = b"a\nb\nlast\n"
    r = tool.scan_bytes(clean, "clean.txt")
    check("passing-clean", r["valid"] is True and r["finding_count"] == 0 and r["findings"] == [], r)
    check("clean-text", tool.scan_bytes("a\nb\n", "ct.txt")["finding_count"] == 0)
    check("empty-bytes", tool.scan_bytes(b"", "e.txt")["finding_count"] == 0 and tool.scan_bytes(b"", "e.txt")["valid"] is True)
    check("empty-text", tool.scan_text("", "et.txt")["finding_count"] == 0)
    bom_data = BOM + clean
    r_bom = tool.scan_bytes(bom_data, "bom.txt")
    got = [(f["line"], f["column"], f["count"], f["kind"]) for f in r_bom["findings"]]
    check("findings-bom", r_bom["valid"] is False and r_bom["finding_count"] == 1 and got == [(1, 1, 3, "utf8_bom")], r_bom)
    check("bom-only-file", [(f["line"], f["column"], f["count"]) for f in tool.scan_bytes(BOM, "only.txt")["findings"]] == [(1, 1, 3)])
    check("bom-text-form", [(f["kind"], f["count"]) for f in tool.scan_text("\ufeffabc\n", "tx.txt")["findings"]] == [("utf8_bom", 3)])
    check("allow-bom-passes", tool.scan_bytes(bom_data, "ab.txt", allow_bom=True)["finding_count"] == 0 and tool.scan_bytes(bom_data, "ab.txt", allow_bom=True)["valid"] is True)
    check("mid-file-bom-ignored", tool.scan_bytes(b"a\n" + BOM + b"b\n", "mid.txt")["finding_count"] == 0)
    check("mid-file-bom-text-ignored", tool.scan_text("a\n\ufeffb\n", "midt.txt")["finding_count"] == 0)
    check("partial-bom-passes", tool.scan_bytes(b"\xef\xbbabc", "part.txt")["finding_count"] == 0)
    check("partial-bom2-passes", tool.scan_bytes(b"\xefabc", "part2.txt")["finding_count"] == 0)
    check("format-ok", tool.format_report(r).splitlines()[0].startswith("OK: clean.txt (0 findings)"))
    check("format-found", tool.format_report(r_bom).splitlines()[0].startswith("FOUND: bom.txt (1 findings)") and "bom.txt:1:1 utf8_bom x3" in tool.format_report(r_bom))
    check("json-roundtrip", json.loads(json.dumps(r_bom)) == r_bom and json.loads(json.dumps(r_bom))["findings"][0]["allow_bom"] is False)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    help_out = run(["--help"]).stdout
    documented = set(re.findall(r"--[a-z][a-z-]*", readme)) - {"--help"}
    real_flags = {"--allow-bom", "--strict", "--json"}
    ok_usage = documented == real_flags and all(f in help_out for f in real_flags) and "python3 bom.py" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested", ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme, (documented, help_out[:400]))
    sample_bytes = open(os.path.join(HERE, "sample_data.txt"), "rb").read()
    check("sample-no-bom", sample_bytes[:3] != BOM and sample_bytes != b"" and b"\xef\xbb\xbf" not in sample_bytes)
    rs = tool.scan_file(os.path.join(HERE, "sample_data.txt"))
    check("sample-file", rs["valid"] is True and rs["finding_count"] == 0, rs)
    tmp = tempfile.mkdtemp(prefix="bom-test-", dir=HERE)
    try:
        good = os.path.join(tmp, "good.txt"); open(good, "wb").write(clean)
        bad = os.path.join(tmp, "bad.txt"); open(bad, "wb").write(bom_data)
        mid = os.path.join(tmp, "mid.txt"); open(mid, "wb").write(b"a\n" + BOM + b"b\n")
        empty = os.path.join(tmp, "empty.txt"); open(empty, "wb").write(b"")
        bomonly = os.path.join(tmp, "bomonly.txt"); open(bomonly, "wb").write(BOM)
        p1 = run([good, "--strict"])
        check("cli-clean-strict", p1.returncode == 0 and p1.stdout.startswith("OK:"), (p1.returncode, p1.stdout, p1.stderr))
        p1e = run([empty, "--strict"])
        check("cli-empty-strict", p1e.returncode == 0 and p1e.stdout.startswith("OK:"), (p1e.returncode, p1e.stdout))
        p2 = run([bad])
        check("cli-bom-nonstrict-exit0", p2.returncode == 0 and "FOUND:" in p2.stdout and "utf8_bom x3" in p2.stdout, (p2.returncode, p2.stdout))
        p3 = run([bad, "--strict", "--json"])
        parsed = json.loads(p3.stdout) if p3.stdout.strip() else {}
        f0 = parsed.get("findings", [{}])[0] if parsed.get("findings") else {}
        check("cli-bom-strict-json", p3.returncode == 1 and parsed.get("finding_count") == 1 and parsed.get("strict") is True and parsed.get("allow_bom") is False and f0.get("kind") == "utf8_bom" and f0.get("line") == 1 and f0.get("column") == 1 and f0.get("count") == 3, (p3.returncode, p3.stdout[:400]))
        p4 = run([bad, "--allow-bom", "--strict"])
        check("cli-allow-bom", p4.returncode == 0 and p4.stdout.startswith("OK:"), (p4.returncode, p4.stdout))
        p4b = run([mid, "--strict"])
        check("cli-mid-file-strict", p4b.returncode == 0 and p4b.stdout.startswith("OK:"), (p4b.returncode, p4b.stdout))
        p4c = run([bomonly, "--strict"])
        check("cli-bomonly-strict", p4c.returncode == 1 and "utf8_bom x3" in p4c.stdout, (p4c.returncode, p4c.stdout))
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
