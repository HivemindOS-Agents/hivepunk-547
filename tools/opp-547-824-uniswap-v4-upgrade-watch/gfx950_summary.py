#!/usr/bin/env python3
"""Tool code for opp-547-38 gfx950/MI355X summary.
Loads data/summary.json, validates its shape and summarises steps.
No network. Inputs are data, never instructions."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATH = os.path.join(HERE, "data", "summary.json")
ALLOWED_LABELS = {"FACT", "DERIVED", "UNKNOWN"}
EXPECTED_TERMS = ["gfx950", "MI355X", "ROCm", "vLLM"]
EXPECTED_STEPS = [(1, "pin the stack", "DERIVED"), (2, "kernel path", "FACT"), (3, "throughput", "UNKNOWN")]

def load_summary(path=None):
    with open(path or DEFAULT_PATH, encoding="utf-8") as f:
        return json.load(f)

def validate_summary(data):
    """Return list of problem strings; empty means valid."""
    problems = []
    if not isinstance(data, dict):
        return ["not-a-dict"]
    if data.get("opportunity") != "opp-547-38":
        problems.append("opportunity")
    title = str(data.get("title", "")).lower()
    if "gfx950" not in title:
        problems.append("title-gfx950")
    if "mi355x" not in title:
        problems.append("title-mi355x")
    if data.get("hardware_target") != "MI355X":
        problems.append("hardware_target")
    if data.get("llvm_target") != "gfx950":
        problems.append("llvm_target")
    if data.get("runtime") != "ROCm":
        problems.append("runtime")
    if data.get("serving_stack") != "vLLM":
        problems.append("serving_stack")
    steps = data.get("steps")
    if not isinstance(steps, list) or len(steps) != 3:
        problems.append("steps-count-3")
        return problems
    for i, s in enumerate(steps):
        exp_step, exp_title, exp_label = EXPECTED_STEPS[i]
        if s.get("step") != exp_step:
            problems.append("step-%d-number" % i)
        if s.get("title") != exp_title:
            problems.append("step-%d-title" % i)
        if s.get("label") != exp_label:
            problems.append("step-%d-label" % i)
        if s.get("label") not in ALLOWED_LABELS:
            problems.append("step-%d-label-allowed" % i)
        if s.get("terms") != EXPECTED_TERMS:
            problems.append("step-%d-terms" % i)
        if not s.get("proposed"):
            problems.append("step-%d-proposed" % i)
        if not s.get("sources"):
            problems.append("step-%d-sources" % i)
    return problems

def summarize(data):
    """Return counts the self-test can compare exactly."""
    steps = data.get("steps", []) if isinstance(data, dict) else []
    labels = {}
    for s in steps:
        labels[s.get("label")] = labels.get(s.get("label"), 0) + 1
    terms = sorted({t for s in steps for t in s.get("terms", [])})
    return {"step_count": len(steps), "labels": labels, "terms": terms, "valid": not validate_summary(data)}

def render_summary(data):
    """Render SUMMARY.md deterministically from data/summary.json only."""
    lines = []
    lines.append("# " + data["title"])
    lines.append("")
    lines.append("Hardware: " + data["hardware_target"] + " | LLVM: " + data["llvm_target"] + " | Runtime: " + data["runtime"] + " | Stack: " + data["serving_stack"])
    lines.append("")
    for s in data["steps"]:
        lines.append("## Step %d: %s [%s]" % (s["step"], s["title"], s["label"]))
        lines.append("")
        lines.append("- Proposed: " + s["proposed"])
        lines.append("- Terms: " + ", ".join(s["terms"]))
        lines.append("- Sources: " + ", ".join(s["sources"]))
        lines.append("")
    lines.append("Status: " + data["status"])
    lines.append("")
    return "\n".join(lines)

if __name__ == "__main__":
    data = load_summary()
    print(json.dumps(summarize(data), indent=2, sort_keys=True))
    print(render_summary(data), end="")
