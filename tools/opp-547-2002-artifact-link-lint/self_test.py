#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("artifact_link_lint", os.path.join(HERE, "artifact_link_lint.py"))
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "artifact_link_lint.py")
results = []

def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))

def read(name):
    p = os.path.join(HERE, name)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""

def read_data(name):
    return read(os.path.join("data", name))

def run(args, cwd=None):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=cwd)

URL = "https://docs.python.org/3/library/os.html"
HFURL = "https://huggingface.co/datasets/" + tool.DATASET
TAIL = "\n## Untested\nCould not confirm: x.\n"
GOOD = {"README.md": "# T\n" + URL + " " + HFURL + TAIL, "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + HFURL + TAIL}
BT = chr(96)
PH = ["https://example.com/x", "https://docs.example.com:8080/y", "http://localhost:3000/z", "http://127.0.0.1:8000/w"]
PH_LINKS = " ".join("[l%d](%s)" % (i, u) for i, u in enumerate(PH))
PH_TEXT = ("# T\n" + PH_LINKS + " [ok](" + URL + ") [look](https://notexample.com/x)\n" "Bare prose https://example.com/bare here.\n" + BT + "[c](https://example.com/incode)" + BT + TAIL)
PH_ART = "# ARTIFACTS\n" + " ".join(PH) + " " + URL + " https://notexample.com/x https://example.com/bare" + TAIL

try:
    check("extract-urls", tool.extract_urls("a " + URL + " b " + HFURL) == [URL, HFURL])
    check("valid-url", tool.is_valid_url(URL) and not tool.is_valid_url("https://nodot") and not tool.is_valid_url("ftp://docs.python.org"))
    check("good-valid", tool.scan_files(GOOD)[0] == [] and tool.scan_files(tool.SAMPLE_FILES)[0] == [], tool.scan_files(GOOD)[0])
    bad = {"README.md": "# T\nhttps://nodot https://nodot " + URL + " " + URL + "\n", "other.md": URL + TAIL}
    pb = tool.scan_files(bad)[0]
    check("bad-flagged", "invalid-url:README.md:https://nodot" in pb and "duplicate-url:README.md:" + URL in pb and "missing-label:README.md:Untested" in pb and "missing-file:ARTIFACTS.md" in pb, pb)
    ins = {"README.md": "# T\nhttp://docs.python.org/a " + URL + "." + TAIL, "ARTIFACTS.md": "# A\nhttp://docs.python.org/a " + URL + "." + TAIL}
    pi = tool.scan_files(ins)[0]
    check("insecure-and-trailing", "insecure-scheme:README.md:http://docs.python.org/a" in pi and "trailing-punct:README.md:" + URL + "." in pi, pi)
    check("empty-link-text", tool.find_empty_link_text("[](" + URL + ")") == [URL] and tool.find_empty_link_text("[x](" + URL + ")") == [])
    miss = {"README.md": "# T\n" + URL + " [ok](other.md) [gone](gone.md)" + TAIL, "other.md": "# O\n" + URL + TAIL}
    check("missing-local-file", "missing-local-file:README.md:gone.md" in tool.scan_files(miss)[0] and not any(p.startswith("missing-local-file:README.md:other.md") for p in tool.scan_files(miss)[0]))
    found = tool.find_placeholder_urls(PH_TEXT)
    check("v6-find-targets", found == PH, found)
    check("v6-find-ignores", tool.find_placeholder_urls("[a](" + URL + ") see https://example.com/bare") == [] and tool.find_placeholder_urls("") == [])
    on = tool.scan_file("README.md", PH_TEXT, include_placeholders=True)["problems"]
    expected_on = ["placeholder-url:README.md:" + u for u in PH]
    check("v6-flag-example-com", "placeholder-url:README.md:https://example.com/x" in on, on)
    check("v6-flag-subdomain-port", "placeholder-url:README.md:https://docs.example.com:8080/y" in on, on)
    check("v6-flag-localhost-port", "placeholder-url:README.md:http://localhost:3000/z" in on, on)
    check("v6-flag-loopback-port", "placeholder-url:README.md:http://127.0.0.1:8000/w" in on, on)
    got_ph = sorted(p for p in on if p.startswith("placeholder-url:"))
    check("v6-flag-exact-set", got_ph == sorted(expected_on), got_ph)
    off = tool.scan_file("README.md", PH_TEXT)["problems"]
    off2 = tool.scan_file("README.md", PH_TEXT, include_placeholders=False)["problems"]
    check("v6-default-no-placeholder-url", not any(p.startswith("placeholder-url:") for p in off) and off == off2, off)
    check("v6-default-is-subset", set(off) == set(p for p in on if not p.startswith("placeholder-url:")), (off, on))
    check("v6-default-keeps-placeholder-host", "placeholder-host:README.md:https://example.com/x" in off, off)
    check("v6-scan-files-default", tool.scan_files({"README.md": PH_TEXT, "ARTIFACTS.md": PH_ART})[0] == tool.scan_files({"README.md": PH_TEXT, "ARTIFACTS.md": PH_ART}, include_placeholders=False)[0])
    check("v6-scan-files-flag", sum(1 for p in tool.findings({"README.md": PH_TEXT, "ARTIFACTS.md": PH_ART}, include_placeholders=True) if p.startswith("placeholder-url:")) == 4)
    with tempfile.TemporaryDirectory() as td:
        rp, ap = os.path.join(td, "README.md"), os.path.join(td, "ARTIFACTS.md")
        with open(rp, "w", encoding="utf-8") as fh: fh.write(PH_TEXT)
        with open(ap, "w", encoding="utf-8") as fh: fh.write(PH_ART)
        files = {"README.md": PH_TEXT, "ARTIFACTS.md": PH_ART}
        fd = {"README.md": td, "ARTIFACTS.md": td}
        c_on = run(["--include-placeholders", rp, ap])
        check("v6-cli-flag", c_on.returncode == 0 and all("placeholder-url:README.md:" + u in c_on.stdout for u in PH), (c_on.returncode, c_on.stderr[:200]))
        c_off = run([rp, ap])
        exp = json.dumps(tool.summarize(files, file_dirs=fd), indent=2, sort_keys=True) + "\n" + tool.render_markdown(files, file_dirs=fd)
        check("v6-cli-default-unchanged", c_off.returncode == 0 and "placeholder-url" not in c_off.stdout and c_off.stdout == exp, (c_off.returncode, c_off.stdout[:150]))
        j_off = run(["--json", rp, ap]); j_on = run(["--json", "--include-placeholders", rp, ap])
        try: po, pn = json.loads(j_off.stdout), json.loads(j_on.stdout)
        except Exception: po = pn = None
        check("v6-json-default-list", j_off.returncode == 0 and isinstance(po, list) and all(isinstance(p, str) for p in po) and not any(p.startswith("placeholder-url:") for p in po) and po == tool.findings(files, file_dirs=fd), j_off.stdout[:150])
        check("v6-json-flag-list", j_on.returncode == 0 and isinstance(pn, list) and all(isinstance(p, str) for p in pn) and sum(1 for p in pn if p.startswith("placeholder-url:")) == 4, j_on.stdout[:150])
        r_off = run(["--json-report", rp, ap]); r_on = run(["--json-report", "--include-placeholders", rp, ap])
        try: ro, rn = json.loads(r_off.stdout), json.loads(r_on.stdout)
        except Exception: ro = rn = None
        check("v7-report-cli-dict", r_off.returncode == 0 and isinstance(ro, dict) and not isinstance(ro, list), r_off.stdout[:150])
        check("v7-report-keys", isinstance(ro, dict) and all(k in ro for k in ("tool", "dataset", "format", "valid", "problem_count", "check_counts", "problems", "files", "include_placeholders")) and ro.get("format") == "json-report" and ro.get("dataset") == tool.DATASET, list(ro.keys()) if isinstance(ro, dict) else ro)
        check("v7-report-problems-match-findings", isinstance(ro, dict) and ro["problems"] == tool.findings(files, file_dirs=fd) and ro["problem_count"] == len(ro["problems"]), ro.get("problem_count") if isinstance(ro, dict) else ro)
        check("v7-report-default-no-placeholder", isinstance(ro, dict) and ro["check_counts"].get("placeholder-url", 0) == 0 and ro["include_placeholders"] is False, ro.get("check_counts") if isinstance(ro, dict) else ro)
        check("v7-report-flag-placeholder4", isinstance(rn, dict) and rn["check_counts"].get("placeholder-url") == 4 and rn["include_placeholders"] is True and rn["problems"] == tool.findings(files, include_placeholders=True, file_dirs=fd), rn.get("check_counts") if isinstance(rn, dict) else rn)
        check("v7-report-files-breakdown", isinstance(rn, dict) and [f["file"] for f in rn["files"]] == ["ARTIFACTS.md", "README.md"] and sum(f["problem_count"] for f in rn["files"]) >= 4 and all("url_count" in f and "problems" in f for f in rn["files"]), rn.get("files") if isinstance(rn, dict) else rn)
        check("v7-report-deterministic", r_off.stdout == json.dumps(tool.build_json_report(files, file_dirs=fd), indent=2, sort_keys=True) + "\n", r_off.stdout[:150])
    bare = read_data("malformed_bare_urls.md"); dup = read_data("malformed_duplicate_links.md"); broken = read_data("malformed_broken_relative_links.md")
    check("fixture-bare-exists", "SYNTHETIC FIXTURE" in bare and "https://nodot" in bare, bare[:100])
    check("fixture-duplicate-exists", "SYNTHETIC FIXTURE" in dup and dup.count(URL) >= 2, dup[:100])
    check("fixture-broken-exists", "SYNTHETIC FIXTURE" in broken and "gone.md" in broken and "missing/deep.md" in broken, broken[:100])
    bare_urls = tool.extract_urls(bare)
    check("fixture-bare-extract", URL in bare_urls and "https://nodot" in bare_urls and "http://docs.python.org/a" in bare_urls, bare_urls)
    bare_probs = tool.scan_file("malformed_bare_urls.md", bare)["problems"]
    check("fixture-bare-invalid", "invalid-url:malformed_bare_urls.md:https://nodot" in bare_probs, bare_probs)
    check("fixture-bare-insecure", "insecure-scheme:malformed_bare_urls.md:http://docs.python.org/a" in bare_probs, bare_probs)
    check("fixture-bare-placeholder-host", "placeholder-host:malformed_bare_urls.md:https://example.com/bare-fixture" in bare_probs, bare_probs)
    check("fixture-bare-valid-not-invalid", "invalid-url:malformed_bare_urls.md:" + URL not in bare_probs, bare_probs)
    dup_probs = tool.scan_file("malformed_duplicate_links.md", dup)["problems"]
    check("fixture-duplicate-url", "duplicate-url:malformed_duplicate_links.md:" + URL in dup_probs, dup_probs)
    check("fixture-duplicate-unique-clean", "duplicate-url:malformed_duplicate_links.md:https://docs.python.org/3/library/path.html" not in dup_probs, dup_probs)
    check("fixture-duplicate-extract-count", tool.extract_urls(dup).count(URL) >= 2, tool.extract_urls(dup))
    broken_files = {"README.md": broken, "other.md": "# O\n" + URL + TAIL}
    broken_probs = tool.scan_files(broken_files)[0]
    check("fixture-broken-gone", "missing-local-file:README.md:gone.md" in broken_probs, broken_probs)
    check("fixture-broken-nested", "missing-local-file:README.md:missing/deep.md" in broken_probs, broken_probs)
    check("fixture-broken-good-relative-ok", not any(p.startswith("missing-local-file:README.md:other.md") for p in broken_probs), broken_probs)
    check("fixture-broken-anchor-ignored", not any("#fixture" in p for p in broken_probs), broken_probs)
    rep_good = tool.build_json_report(GOOD)
    check("v7-report-good-valid", rep_good["valid"] is True and rep_good["problem_count"] == 0 and rep_good["check_counts"] == {} and rep_good["problems"] == [], rep_good)
    rep_bare = tool.build_json_report({"README.md": bare, "ARTIFACTS.md": "# A\n" + TAIL})
    check("v7-report-fixture-bare", "invalid-url:README.md:https://nodot" in rep_bare["problems"] and rep_bare["check_counts"].get("invalid-url", 0) >= 1 and rep_bare["valid"] is False, rep_bare)
    rep_dup = tool.build_json_report({"README.md": dup, "ARTIFACTS.md": "# A\n" + URL + TAIL})
    check("v7-report-fixture-duplicate", rep_dup["check_counts"].get("duplicate-url", 0) >= 1 and any(p.startswith("duplicate-url:README.md:") for p in rep_dup["problems"]), rep_dup)
    rep_broken = tool.build_json_report(broken_files)
    check("v7-report-fixture-broken", rep_broken["check_counts"].get("missing-local-file", 0) >= 2 and "missing-local-file:README.md:gone.md" in rep_broken["problems"], rep_broken)
    check("v7-report-json-roundtrip", json.loads(json.dumps(rep_broken)) == rep_broken and sum(rep_broken["check_counts"].values()) == rep_broken["problem_count"])
    page = read(os.path.join("app", "index.html"))
    check("app-page-exists", bool(page) and page.strip().startswith("<!doctype html>"), page[:80])
    check("app-page-references-tool", "artifact_link_lint.py" in page and "--json-report" in page and "build_json_report" in page, page[:120])
    check("app-page-references-fixtures", all(s in page for s in ("data/malformed_bare_urls.md", "data/malformed_duplicate_links.md", "data/malformed_broken_relative_links.md", "data/sample_problems.csv")), page[:120])
    check("app-page-offline-sample", "offline" in page.lower() and URL in page and "Untested" in page and "Could not confirm" in page, page[:120])
    readme = read("README.md")
    check("readme-usage-untested", all(s in readme for s in ("python3 artifact_link_lint.py", "python3 self_test.py", "--json", "--json-report", "build_json_report", "check_counts", "--include-placeholders", "placeholder-url", "insecure-scheme", "trailing-punct", "duplicate-url", "empty-link-text", "missing-local-file", "Untested", "Could not confirm", tool.DATASET, "agent-memory-lint-fixtures")), readme[:100])
    check("readme-app-page", "app/index.html" in readme, readme[:100])
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
