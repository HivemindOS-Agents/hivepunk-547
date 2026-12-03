#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, importlib.util, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("gfx950_summary", os.path.join(HERE, "gfx950_summary.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
try:
    data_path = os.path.join(HERE, "data", "summary.json")
    check("data-present", os.path.isfile(data_path))
    data = tool.load_summary(data_path)
    check("load-default", tool.load_summary() == data)
    check("synth-valid", tool.validate_summary(data) == [], tool.validate_summary(data))
    summary = tool.summarize(data)
    check("synth-step-count", summary["step_count"] == 3, summary)
    check("synth-labels", summary["labels"] == {"DERIVED": 1, "FACT": 1, "UNKNOWN": 1}, summary)
    check("summarize-exact", summary == {"step_count": 3, "labels": {"DERIVED": 1, "FACT": 1, "UNKNOWN": 1}, "terms": ["MI355X", "ROCm", "gfx950", "vLLM"], "valid": True}, summary)
    bad = copy.deepcopy(data); bad["steps"][0]["label"] = "BAD"
    bad_problems = tool.validate_summary(bad)
    check("synth-bad-label-flagged", "step-0-label" in bad_problems and "step-0-label-allowed" in bad_problems, bad_problems)
    check("validate-none", tool.validate_summary(None) == ["not-a-dict"])
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "gfx950_summary.py" in rtext and "data/summary.json" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
