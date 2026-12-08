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

def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30)

URL = "https://docs.python.org/3/library/os.html"
INSECURE = "http://docs.python.org/a"
TAIL = "\n## Untested\nCould not confirm: x.\n"
GOOD = {"README.md": "# T\n" + URL + " " + TAIL, "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + TAIL}

try:
    # insecure-http: good case (no plain http)
    good = tool.scan_file("README.md", GOOD["README.md"])["problems"]
    check("insecure-http-good", not any(p.startswith("insecure-http:") for p in good), good)

    # insecure-http: fixture case
    fx = read_data("malformed_insecure_http.md")
    check("insecure-http-fixture-exists", "SYNTHETIC FIXTURE" in fx and INSECURE in fx, fx[:100])
    fprobs = tool.scan_file("malformed_insecure_http.md", fx)["problems"]
    check("insecure-http-fixture-flagged", ("insecure-http:malformed_insecure_http.md:" + INSECURE) in fprobs, fprobs)
    check("insecure-http-fixture-bare", "insecure-http:malformed_insecure_http.md:http://docs.python.org/b" in fprobs, fprobs)
    check("insecure-http-fixture-control-clean", not any("https://" in p for p in fprobs if p.startswith("insecure-http:")), fprobs)
    check("insecure-http-is-http-only", tool.is_insecure_http(INSECURE) and not tool.is_insecure_http(URL))

    # insecure-http: JSON round-trip
    rep = tool.build_json_report({"README.md": fx, "ARTIFACTS.md": "# A\n" + URL + TAIL})
    check("insecure-http-json-count", rep["check_counts"].get("insecure-http", 0) >= 2, rep["check_counts"])
    check("insecure-http-json-valid-false", rep["valid"] is False and rep["problem_count"] == len(rep["problems"]), rep["valid"])
    check("insecure-http-json-roundtrip", json.loads(json.dumps(rep)) == rep)

except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
