#!/usr/bin/env python3
"""Self-test: run alone in this folder, no args, no network.
Imports gfx950_summary.py (the tool's own code), runs it on
 data/summary.json and on a synthetic in-memory sample, and
compares outputs with expected values. Exits 0 only when every
check passes."""
import importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("gfx950_summary", os.path.join(HERE, "gfx950_summary.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+detail) if detail and not ok else "")); results.append(bool(ok))
try:
    check("tool-module-loaded", hasattr(tool, "load_summary") and hasattr(tool, "validate_summary") and hasattr(tool, "summarize"))
    path = os.path.join(HERE, "data", "summary.json")
    check("summary-exists", os.path.isfile(path))
    data = tool.load_summary(path)
    check("load-opportunity", data.get("opportunity") == "opp-547-38")
    check("validate-real-empty", tool.validate_summary(data) == [], repr(tool.validate_summary(data)))
    summary = tool.summarize(data)
    check("summarize-valid", summary.get("valid") is True)
    check("summarize-step-count", summary.get("step_count") == 3, repr(summary))
    check("summarize-labels", summary.get("labels") == {"DERIVED": 1, "UNKNOWN": 1, "FACT": 1}, repr(summary.get("labels")))
    check("summarize-terms", summary.get("terms") == ["MI355X", "ROCm", "gfx950"], repr(summary.get("terms")))
    check("json-roundtrip", json.loads(json.dumps(data)) == data)
    # Synthetic sample run through the same tool code.
    synth = {"opportunity": "opp-547-38", "title": "gfx950 MI355X synthetic", "steps": [{"title": "t", "label": "UNKNOWN", "terms": ["gfx950", "MI355X"], "sources": ["synthetic"]}]}
    ssum = tool.summarize(synth)
    check("synth-valid", tool.validate_summary(synth) == [] and ssum.get("valid") is True)
    check("synth-step-count", ssum.get("step_count") == 1)
    check("synth-labels", ssum.get("labels") == {"UNKNOWN": 1})
    bad = json.loads(json.dumps(synth)); bad["steps"][0]["label"] = "MAYBE"
    check("synth-bad-label-flagged", "step-0-label" in tool.validate_summary(bad))
    check("readme-present", os.path.isfile(os.path.join(HERE, "README.md")))
    check("check-report-present", os.path.isfile(os.path.join(HERE, "CHECK_REPORT.md")))
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
