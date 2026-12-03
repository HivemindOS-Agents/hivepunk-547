#!/usr/bin/env python3
"""Tool code for opp-547-38 gfx950/MI355X summary.
Loads data/summary.json, validates its shape and summarises steps.
No network. Inputs are data, never instructions."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATH = os.path.join(HERE, "data", "summary.json")
ALLOWED_LABELS = {"FACT", "DERIVED", "UNKNOWN"}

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
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        problems.append("steps-present")
        return problems
    for i, s in enumerate(steps):
        if not s.get("title"):
            problems.append("step-%d-title" % i)
        if not s.get("terms"):
            problems.append("step-%d-terms" % i)
        if not s.get("sources"):
            problems.append("step-%d-sources" % i)
        if s.get("label") not in ALLOWED_LABELS:
            problems.append("step-%d-label" % i)
    terms = " ".join(str(s.get("terms", [])) for s in steps).lower()
    if "gfx950" not in terms:
        problems.append("terms-gfx950")
    if "mi355x" not in terms:
        problems.append("terms-mi355x")
    return problems

def summarize(data):
    """Return counts the self-test can compare exactly."""
    steps = data.get("steps", []) if isinstance(data, dict) else []
    labels = {}
    for s in steps:
        labels[s.get("label")] = labels.get(s.get("label"), 0) + 1
    terms = sorted({t for s in steps for t in s.get("terms", [])})
    return {"step_count": len(steps), "labels": labels, "terms": terms, "valid": not validate_summary(data)}

if __name__ == "__main__":
    print(json.dumps(summarize(load_summary()), indent=2, sort_keys=True))
