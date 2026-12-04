#!/usr/bin/env python3
"""gfx950 MI355X vLLM ROCm summary (opp-547-38). No network, no install."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "summary.json")
REQUIRED_TERMS = ("gfx950", "MI355X", "ROCm", "vLLM")
LABELS = ("FACT", "DERIVED", "UNKNOWN")

def load_summary(path=None):
    with open(path or DATA, encoding="utf-8") as f:
        return json.load(f)

def validate(data):
    problems = []
    if not isinstance(data, dict):
        return ["not-a-dict"]
    if data.get("hardware_target") != "MI355X":
        problems.append("hardware_target:" + str(data.get("hardware_target")))
    if data.get("llvm_target") != "gfx950":
        problems.append("llvm_target:" + str(data.get("llvm_target")))
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        return sorted(problems + ["steps:missing"])
    for s in steps:
        if not isinstance(s, dict):
            problems.append("step:not-a-dict"); continue
        if s.get("label") not in LABELS:
            problems.append("step.%s:label:%s" % (s.get("step"), s.get("label")))
        terms = s.get("terms") or []
        for t in REQUIRED_TERMS:
            if t not in terms:
                problems.append("step.%s:term:%s" % (s.get("step"), t))
        if not s.get("sources"):
            problems.append("step.%s:sources:missing" % s.get("step"))
    return sorted(problems)

def summarize(data=None):
    d = data if data is not None else load_summary()
    problems = validate(d)
    steps = d.get("steps", []) if isinstance(d, dict) else []
    counts = {lab: sum(1 for s in steps if isinstance(s, dict) and s.get("label") == lab) for lab in LABELS}
    return {"valid": not problems, "problems": problems, "step_count": len(steps), "label_counts": counts, "hardware_target": d.get("hardware_target") if isinstance(d, dict) else None, "llvm_target": d.get("llvm_target") if isinstance(d, dict) else None, "status": d.get("status") if isinstance(d, dict) else None}

def render_markdown(data=None):
    d = data if data is not None else load_summary()
    s = summarize(d)
    lines = ["# " + str(d.get("title", "gfx950 MI355X vLLM ROCm summary")), "", "Hardware: " + str(d.get("hardware_target")) + " | Target: " + str(d.get("llvm_target")) + " | Status: " + str(d.get("status")), "", "Steps: " + str(s["step_count"]) + " | FACT: " + str(s["label_counts"]["FACT"]) + " | DERIVED: " + str(s["label_counts"]["DERIVED"]) + " | UNKNOWN: " + str(s["label_counts"]["UNKNOWN"]), "", "Valid: " + str(s["valid"]), ""]
    for step in d.get("steps", []):
        lines.append("- Step " + str(step.get("step")) + ": " + str(step.get("title")) + " [" + str(step.get("label")) + "] - " + str(step.get("proposed")))
    lines += ["", "Note: " + str(d.get("note", "")), ""]
    return "\n".join(lines)

if __name__ == "__main__":
    print(json.dumps(summarize(), indent=2, sort_keys=True))
    print(render_markdown(), end="")
