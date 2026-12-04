#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("gfx950_summary")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
try:
    data = tool.load_summary()
    check("validate", tool.validate_summary(data) == [], tool.validate_summary(data))
    s = tool.summarize(data)
    check("summarize-step-count", s["step_count"] == 3, s)
    check("summarize-labels", s["labels"] == {"DERIVED": 1, "FACT": 1, "UNKNOWN": 1}, s)
    check("summarize-terms", s["terms"] == ["MI355X", "ROCm", "gfx950", "vLLM"], s)
    check("summarize-valid", s["valid"] is True, s)
    rendered = tool.render_summary(data)
    summary_path = os.path.join(HERE, "SUMMARY.md")
    on_disk = open(summary_path, encoding="utf-8").read() if os.path.isfile(summary_path) else ""
    check("render-matches-summary", rendered == on_disk, repr(rendered[:80]))
    bad = copy.deepcopy(data); bad["steps"][0]["label"] = "NOPE"
    check("synth-bad-label-flagged", tool.validate_summary(bad) != [], tool.validate_summary(bad))
    check("synth-valid", tool.validate_summary(copy.deepcopy(data)) == [])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "README.md")) else ""
    check("readme-present", bool(readme))
    check("readme-untested", "Untested" in readme and "Could not confirm" in readme, readme[:80])
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
