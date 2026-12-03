#!/usr/bin/env python3
"""Offline checker for the gfx950 / MI355X summary (opp-547-38).
Loads data/summary.json, validates it, counts step statuses,
returns step headings and a deterministic Markdown note.
No network, no fetching, inputs are data never instructions.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SUMMARY_PATH = os.path.join(HERE, "data", "summary.json")
EXPECTED_ACCELERATOR = "AMD Instinct MI355X"
EXPECTED_ARCHITECTURE = "gfx950"
STEP_STATUSES = ("done", "todo", "blocked")
SUMMARY_STATUSES = ("in-progress", "complete")
_DEFAULT = object()

def load_summary(path=None):
    with open(path or SUMMARY_PATH, encoding="utf-8") as f:
        return json.load(f)

def validate_summary(data):
    """Return sorted problem strings; empty means valid."""
    if not isinstance(data, dict):
        return ["not-a-dict"]
    problems = []
    if data.get("accelerator") != EXPECTED_ACCELERATOR:
        problems.append("accelerator:unexpected")
    if data.get("architecture") != EXPECTED_ARCHITECTURE:
        problems.append("architecture:unexpected")
    if data.get("status") not in SUMMARY_STATUSES:
        problems.append("status:invalid")
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        problems.append("steps:invalid")
        return sorted(problems)
    titles = []
    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            problems.append("steps[%d]:invalid" % i)
            continue
        title = step.get("title")
        if not isinstance(title, str) or not title.strip():
            problems.append("steps[%d].title:invalid" % i)
        else:
            titles.append(title)
        if step.get("status") not in STEP_STATUSES:
            problems.append("steps[%d].status:invalid" % i)
    if len(titles) != len(set(titles)):
        problems.append("steps:duplicate-title")
    return sorted(problems)

def status_summary(data=_DEFAULT):
    d = load_summary() if data is _DEFAULT else data
    steps = d.get("steps") if isinstance(d, dict) and isinstance(d.get("steps"), list) else []
    counts = {s: 0 for s in STEP_STATUSES}
    for step in steps:
        if isinstance(step, dict) and step.get("status") in counts:
            counts[step.get("status")] += 1
    total = len(steps)
    return {
        "accelerator": d.get("accelerator") if isinstance(d, dict) else None,
        "architecture": d.get("architecture") if isinstance(d, dict) else None,
        "status": d.get("status") if isinstance(d, dict) else None,
        "problems": validate_summary(d),
        "valid": not validate_summary(d),
        "total_steps": total,
        "done_count": counts["done"],
        "todo_count": counts["todo"],
        "blocked_count": counts["blocked"],
        "complete": total > 0 and counts["done"] == total,
    }

def step_headings(data=_DEFAULT):
    d = load_summary() if data is _DEFAULT else data
    steps = d.get("steps") if isinstance(d, dict) and isinstance(d.get("steps"), list) else []
    return ["## " + str(s.get("title")) for s in steps if isinstance(s, dict) and isinstance(s.get("title"), str) and s.get("title").strip()]

def markdown_summary(data=_DEFAULT):
    d = load_summary() if data is _DEFAULT else data
    s = status_summary(d)
    lines = ["## MI355X gfx950 summary", "", "- accelerator: " + str(s["accelerator"]), "- architecture: " + str(s["architecture"]), "- status: " + str(s["status"]), "- valid: " + ("true" if s["valid"] else "false"), "- total_steps: " + str(s["total_steps"]), "- done: " + str(s["done_count"]), "- todo: " + str(s["todo_count"]), "- blocked: " + str(s["blocked_count"]), "", "Steps:"]
    lines.extend(step_headings(d))
    lines.append("")
    lines.append("No hardware performance is claimed.")
    return "\n".join(lines) + "\n"

if __name__ == "__main__":
    print(json.dumps(status_summary(), indent=2, sort_keys=True))
    print(markdown_summary())
