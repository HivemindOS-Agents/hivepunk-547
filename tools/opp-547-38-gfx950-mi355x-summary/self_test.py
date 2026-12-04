#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, importlib.util, os, socket, sys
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
GOOD = {"title": "gfx950 MI355X vLLM ROCm summary", "hardware_target": "MI355X", "llvm_target": "gfx950", "status": "in-progress", "note": "Proposed plan only.", "steps": [{"step": 1, "title": "pin the stack", "label": "DERIVED", "terms": ["gfx950", "MI355X", "ROCm", "vLLM"], "proposed": "Pin versions", "sources": ["https://rocm.docs.amd.com/"]}, {"step": 2, "title": "kernel path", "label": "FACT", "terms": ["gfx950", "MI355X", "ROCm", "vLLM"], "proposed": "Confirm kernels", "sources": ["https://rocm.docs.amd.com/"]}, {"step": 3, "title": "throughput", "label": "UNKNOWN", "terms": ["gfx950", "MI355X", "ROCm", "vLLM"], "proposed": "Smoke test", "sources": ["https://docs.vllm.ai/en/latest/installation/gpu.html"]}]}
try:
    s = tool.summarize(GOOD)
    check("synth-valid", s["valid"] is True and s["step_count"] == 3 and s["label_counts"] == {"FACT": 1, "DERIVED": 1, "UNKNOWN": 1}, s)
    check("synth-targets", s["hardware_target"] == "MI355X" and s["llvm_target"] == "gfx950")
    bad = copy.deepcopy(GOOD); bad["llvm_target"] = "gfx900"
    check("bad-target-flagged", tool.validate(bad) == ["llvm_target:gfx900"], tool.validate(bad))
    bad2 = copy.deepcopy(GOOD); bad2["steps"][0]["terms"] = ["gfx950"]
    check("missing-terms-flagged", "step.1:term:MI355X" in tool.validate(bad2), tool.validate(bad2))
    md = tool.render_markdown(GOOD)
    check("render-markdown", "MI355X" in md and "gfx950" in md and "ROCm" in md and "vLLM" in md and "FACT: 1" in md and "UNKNOWN: 1" in md, md[:120])
    readme_path = os.path.join(HERE, "README.md")
    readme = open(readme_path, encoding="utf-8").read() if os.path.isfile(readme_path) else ""
    check("readme-present", bool(readme))
    check("readme-usage-untested", "python3 self_test.py" in readme and "Untested" in readme and "Could not confirm" in readme, readme[:100])
    summary_path = os.path.join(HERE, "SUMMARY.md")
    summary = open(summary_path, encoding="utf-8").read() if os.path.isfile(summary_path) else ""
    check("summary-present", bool(summary))
    check("summary-steps", "pin the stack" in summary and "kernel path" in summary and "throughput" in summary and "gfx950" in summary and "MI355X" in summary, summary[:100])
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
