#!/usr/bin/env python3
"""Check MI355X/gfx950 summary data. No network. Input is data only."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "data", "summary.json")
EXPECTED_ACCELERATOR = "AMD Instinct MI355X"
EXPECTED_ARCHITECTURE = "gfx950"
ALLOWED_STEP_STATUSES = ("done", "todo", "in-progress")

def load_summary(path=None):
    with open(path or DATA_PATH, encoding="utf-8") as f:
        return json.load(f)

def validate_summary(data):
    problems = []
    if not isinstance(data, dict):
        return ["not-a-dict"]
    if data.get("accelerator") != EXPECTED_ACCELERATOR:
        problems.append("accelerator:" + str(data.get("accelerator")))
    if data.get("architecture") != EXPECTED_ARCHITECTURE:
        problems.append("architecture:" + str(data.get("architecture")))
    if data.get("status") not in ("in-progress", "complete", "todo"):
        problems.append("status:" + str(data.get("status")))
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        problems.append("steps:missing")
        return sorted(problems)
    seen = set()
    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            problems.append("step-%d:not-a-dict" % i)
            continue
        title = step.get("title")
        if not isinstance(title, str) or not title.strip():
            problems.append("step-%d:title-missing" % i)
        elif title in seen:
            problems.append("step-duplicate:" + title)
        else:
            seen.add(title)
        if step.get("status") not in ALLOWED_STEP_STATUSES:
            problems.append("step-bad-status:" + str(title) + ":" + str(step.get("status")))
    return sorted(problems)

def summarize(data):
    steps = data.get("steps", []) if isinstance(data, dict) else []
    done = sum(1 for s in steps if isinstance(s, dict) and s.get("status") == "done")
    todo = sum(1 for s in steps if isinstance(s, dict) and s.get("status") == "todo")
    in_progress = sum(1 for s in steps if isinstance(s, dict) and s.get("status") == "in-progress")
    return {"accelerator": data.get("accelerator") if isinstance(data, dict) else None, "architecture": data.get("architecture") if isinstance(data, dict) else None, "status": data.get("status") if isinstance(data, dict) else None, "done": done, "todo": todo, "in-progress": in_progress, "total": len(steps), "complete": bool(steps) and todo == 0 and in_progress == 0 and done == len(steps), "problems": validate_summary(data)}

def main():
    data = load_summary()
    print(json.dumps(summarize(data), indent=2, sort_keys=True))
    return 0 if not validate_summary(data) else 1

if __name__ == "__main__":
    sys.exit(main())
