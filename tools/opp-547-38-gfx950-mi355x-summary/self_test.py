#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, os, socket, sys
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
def read(name):
    p = os.path.join(HERE, name)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
GOOD = {"title": "t", "hardware_target": "MI355X", "llvm_target": "gfx950", "status": "in-progress", "note": "n", "steps": [{"step": 1, "title": "one", "label": "FACT", "proposed": "p1", "terms": ["gfx950", "MI355X", "ROCm", "vLLM"], "sources": ["https://rocm.docs.amd.com/"]}, {"step": 2, "title": "two", "label": "DERIVED", "proposed": "p2", "terms": ["gfx950", "MI355X", "ROCm", "vLLM"], "sources": ["https://rocm.docs.amd.com/"]}, {"step": 3, "title": "three", "label": "UNKNOWN", "proposed": "p3", "terms": ["gfx950", "MI355X", "ROCm", "vLLM"], "sources": ["https://docs.vllm.ai/"]}]}
try:
    check("synthetic-valid", tool.validate(GOOD) == [] and tool.summarize(GOOD)["valid"] is True and tool.summarize(GOOD)["step_count"] == 3 and tool.summarize(GOOD)["label_counts"] == {"FACT": 1, "DERIVED": 1, "UNKNOWN": 1}, tool.summarize(GOOD))
    bad = {"hardware_target": "MI355X", "llvm_target": "gfx950", "status": "x", "steps": [{"step": 1, "title": "one", "label": "FACT", "proposed": "p", "terms": ["gfx950"], "sources": ["s"]}]}
    probs = tool.validate(bad)
    check("missing-terms-flagged", "step.1:term:MI355X" in probs and "step.1:term:ROCm" in probs and "step.1:term:vLLM" in probs, probs)
    md = tool.render_markdown(GOOD)
    check("render-markdown", md.startswith("# t") and "Step 1: one [FACT]" in md and "Step 3: three [UNKNOWN]" in md and "Valid: True" in md, md[:120])
    readme = read("README.md")
    check("readme-present", bool(readme))
    check("readme-usage-untested", "python3 gfx950_summary.py" in readme and "python3 self_test.py" in readme and "Untested" in readme and "Could not confirm" in readme, readme[:100])
    summary = read("SUMMARY.md")
    check("summary-present", bool(summary))
    check("summary-steps", "Step 1:" in summary and "Step 2:" in summary and "Step 3:" in summary and "MI355X" in summary and "gfx950" in summary and "Could not confirm" in summary, summary[:100])
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
