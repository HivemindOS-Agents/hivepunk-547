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
EXPECTED_SUMMARY = {"step_count": 3, "labels": {"DERIVED": 1, "FACT": 1, "UNKNOWN": 1}, "terms": ["MI355X", "ROCm", "gfx950", "vLLM"], "valid": True}
try:
    data = tool.load_summary()
    check("load-default", tool.load_summary(os.path.join(HERE, "data", "summary.json")) == data)
    check("validate-exact", tool.validate_summary(data) == [], tool.validate_summary(data))
    check("summarize-exact", tool.summarize(data) == EXPECTED_SUMMARY, tool.summarize(data))
    check("hardware-stack", data.get("hardware_target") == "MI355X" and data.get("llvm_target") == "gfx950" and data.get("runtime") == "ROCm" and data.get("serving_stack") == "vLLM", data)
    check("step-labels", [(s.get("step"), s.get("label")) for s in data.get("steps", [])] == [(1, "DERIVED"), (2, "FACT"), (3, "UNKNOWN")])
    rendered = tool.render_summary(data)
    sp = os.path.join(HERE, "SUMMARY.md")
    check("summary-present", os.path.isfile(sp))
    stext = open(sp, encoding="utf-8").read() if os.path.isfile(sp) else ""
    check("summary-matches-render-exact", stext == rendered, repr(stext[:200]) + " vs " + repr(rendered[:200]))
    check("summary-terms-labels", "MI355X" in stext and "gfx950" in stext and "ROCm" in stext and "vLLM" in stext and "[DERIVED]" in stext and "[FACT]" in stext and "[UNKNOWN]" in stext)
    synth = copy.deepcopy(data)
    synth["steps"][0]["label"] = "BAD"
    check("synth-bad-label-flagged", "step-0-label" in tool.validate_summary(synth) and "step-0-label-allowed" in tool.validate_summary(synth), tool.validate_summary(synth))
    synth2 = copy.deepcopy(data); synth2["steps"] = synth2["steps"][:2]
    check("synth-step-count", tool.validate_summary(synth2) == ["steps-count-3"] and tool.summarize(synth2)["step_count"] == 2, tool.validate_summary(synth2))
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "gfx950_summary.py" in rtext and "SUMMARY.md" in rtext and "data/summary.json" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
