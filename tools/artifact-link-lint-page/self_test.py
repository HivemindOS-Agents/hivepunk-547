#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, re, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("artifact_link_lint", os.path.join(HERE, "artifact_link_lint.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else "")); results.append(bool(ok))
GOOD = "# T\nhttps://docs.python.org/3/library/os.html\n## Untested\nCould not confirm: ok.\n"
BAD = "# T\nhttps://nodot https://docs.python.org/a https://docs.python.org/a http://docs.python.org/b [gone](gone.md) [ok](https://docs.python.org/3/library/os.html)\n## Untested\nCould not confirm: ok.\n"
EXPECTED_JSON_KEYS = {"tool", "format", "valid", "problem_count", "check_counts", "problems", "file", "source_char_count"}
EXPECTED_PROBLEM_KEYS = {"check", "file", "target"}
try:
    check("good-clean", tool.findings({"a.md": GOOD}) == [], tool.findings({"a.md": GOOD}))
    probs = tool.findings({"a.md": BAD})
    check("bare-invalid", any(p.startswith("invalid-url:") for p in probs), probs)
    check("duplicate", any(p.startswith("duplicate-url:") for p in probs), probs)
    check("insecure", any(p.startswith("insecure-http:") for p in probs), probs)
    check("broken-relative", any(p.startswith("missing-local-file:") for p in probs), probs)
    rep = tool.build_json_report({"a.md": BAD})
    check("json-valid-false", rep["valid"] is False and rep["problem_count"] == len(rep["problems"]) and rep["check_counts"].get("insecure-http", 0) >= 1, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    # CLI report shape the page JSON mirrors (stable keys)
    check("cli-json-keys", {"tool", "format", "valid", "problem_count", "check_counts", "problems"} <= set(rep), sorted(rep))
    check("cli-json-format", rep["format"] == "json-report" and rep["tool"] == "artifact-link-lint", rep)
    page_path = os.path.join(HERE, "app", "index.html")
    page = open(page_path, encoding="utf-8").read() if os.path.isfile(page_path) else ""
    check("page-exists-interactive", "<textarea" in page and "Check links" in page and "Copy usage" in page and "Copy JSON report" in page and "artifact_link_lint.py" in page)
    check("page-no-network", not re.search(r"fetch\s*\(|XMLHttpRequest|src\s*=\s*['\"]https?:|href\s*=\s*['\"]https?:", page), "network reference found")
    check("page-checks-present", all(s in page for s in ["duplicate-url", "insecure-http", "missing-local-file", "invalid-url"]))
    # JSON report export: shape keys present in page builder and rendered via JSON.stringify
    check("page-json-builder", "buildJsonReport" in page and "JSON.stringify" in page and "jsonOut" in page)
    check("page-json-shape-keys", all(('"%s"' % k) in page or (k + ":") in page for k in EXPECTED_JSON_KEYS), "missing json key")
    check("page-json-problem-shape", all(k in page for k in EXPECTED_PROBLEM_KEYS), "missing problem key")
    check("page-json-copy", "copyJson" in page and "Copy JSON report" in page)
    # The page problem objects are built from the same split as CLI strings check:file:target
    check("page-json-parses-problems", "split(':'," in page or 'split(":",' in page or ".split(':')" in page.replace('"', "'"), "no problem split found")
    check("page-json-valid-logic", "problem_count" in page and "check_counts" in page and "valid:" in page)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
