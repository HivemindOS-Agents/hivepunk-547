#!/usr/bin/env python3
"""Self-test: run alone in this folder, no args, no network.
Imports gfx950_summary.py (the tool's own code), runs it on
data/summary.json and a synthetic sample, compares outputs
exactly, including the three vLLM steps and gfx950/MI355X
fields. Exits 0 only when every check passes."""
import importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("gfx950_summary", os.path.join(HERE, "gfx950_summary.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+str(detail)) if detail and not ok else "")); results.append(bool(ok))
try:
    check("tool-module-loaded", hasattr(tool, "load_summary") and hasattr(tool, "validate_summary") and hasattr(tool, "summarize"))
    path = os.path.join(HERE, "data", "summary.json")
    check("summary-exists", os.path.isfile(path))
    data = tool.load_summary(path)
    check("fields-exact", data.get("opportunity") == "opp-547-38" and data.get("hardware_target") == "MI355X" and data.get("llvm_target") == "gfx950" and data.get("runtime") == "ROCm" and data.get("serving_stack") == "vLLM", data)
    check("title-gfx950-mi355x", "gfx950" in str(data.get("title","")).lower() and "mi355x" in str(data.get("title","")).lower())
    check("valid-empty", tool.validate_summary(data) == [], tool.validate_summary(data))
    expected = {"step_count": 3, "labels": {"DERIVED": 1, "FACT": 1, "UNKNOWN": 1}, "terms": ["MI355X", "ROCm", "gfx950", "vLLM"], "valid": True}
    got = tool.summarize(data)
    check("summarize-exact", got == expected, got)
    check("summarize-json-roundtrip", json.loads(json.dumps(got)) == got)
    steps = data.get("steps", [])
    check("three-steps", len(steps) == 3 and [s.get("step") for s in steps] == [1, 2, 3])
    check("step-titles", [s.get("title") for s in steps] == ["pin the stack", "kernel path", "throughput"])
    check("step-labels", [s.get("label") for s in steps] == ["DERIVED", "FACT", "UNKNOWN"])
    check("step-terms-exact", all(s.get("terms") == ["gfx950", "MI355X", "ROCm", "vLLM"] for s in steps))
    synth = json.loads(json.dumps(data)); synth["steps"][0]["label"] = "WRONG"
    check("synth-bad-label-flagged", tool.validate_summary(synth) != [] and tool.summarize(synth)["valid"] is False)
    check("synth-labels", tool.summarize(synth)["labels"] == {"WRONG": 1, "FACT": 1, "UNKNOWN": 1})
    summary_path = os.path.join(HERE, "SUMMARY.md")
    check("summary-md-exists", os.path.isfile(summary_path))
    text = open(summary_path, encoding="utf-8").read() if os.path.isfile(summary_path) else ""
    check("summary-md-steps", all(x in text for x in ["Step 1", "Step 2", "Step 3", "pin the stack", "kernel path", "throughput"]))
    check("summary-md-labels", all(x in text for x in ["DERIVED", "FACT", "UNKNOWN"]))
    check("summary-md-terms", all(x in text for x in ["gfx950", "MI355X", "ROCm", "vLLM"]))
    readme_path = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(readme_path))
    rtext = open(readme_path, encoding="utf-8").read() if os.path.isfile(readme_path) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
