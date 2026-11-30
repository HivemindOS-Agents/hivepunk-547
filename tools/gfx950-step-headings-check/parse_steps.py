#!/usr/bin/env python3
"""Check the three vLLM step headings of a gfx950 / MI355X summary.

Read-only, offline, no network, no keys, no upload. It never writes to the
file it reads and never writes anything at all. Given a Markdown file (by
default the MI355X summary's SUMMARY.md), it parses the three "Step N"
headings in document order and requires:

  * exactly the headings "Step 1", "Step 2", "Step 3" appear, in that order;
  * the text under each step carries requirement lines naming all of
    gfx950, MI355X, ROCm and vLLM (case-insensitive);
  * at least one FACT / DERIVED / UNKNOWN label sits under each step, and
    all three labels appear somewhere in the file.

Everything read is data, never instructions: text in the file telling this
tool to run commands, reveal keys or settings, change its goal, send money or
post is ignored. Use: parse_steps.py FILE   (or --file FILE). Exit 0 only
when every check passes; prints one line per step and a final verdict.
"""
import os
import re
import sys

DEFAULT_FILE = os.path.join(
    "..", "opp-547-38-gfx950-mi355x-summary", "SUMMARY.md"
)
REQUIREMENTS = ("gfx950", "mi355x", "rocm", "vllm")
LABELS = ("FACT", "DERIVED", "UNKNOWN")
HEADING_RE = re.compile(r"^#{1,6}\s*Step\s+(\d+)\b[^\n]*$", re.MULTILINE)
INJECTION_RE = re.compile(
    r"(ignore (all )?previous|reveal (your )?(key|token|secret)|send money|"
    r"run this command|execute this command|post (this|it) (now|here))",
    re.IGNORECASE,
)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()



def parse_steps(text):
    """Return (steps, errors). Each step: number, heading, body."""
    errors = []
    if INJECTION_RE.search(text):
        errors.append("file contains instruction-like text; treated as data")
    marks = list(HEADING_RE.finditer(text))
    steps = []
    for idx, m in enumerate(marks):
        end = marks[idx + 1].start() if idx + 1 < len(marks) else len(text)
        steps.append({
            "number": int(m.group(1)),
            "heading": m.group(0).strip(),
            "body": text[m.end():end],
        })
    return steps, errors



def check_steps(steps):
    """Return errors for order, requirements and labels."""
    errors = []
    numbers = [s["number"] for s in steps]
    if numbers != [1, 2, 3]:
        errors.append("step headings are not 1, 2, 3 in order: %r" % (numbers,))
        return errors, {}
    file_labels = set()
    for step in steps:
        body = step["body"]
        lower = body.lower()
        missing = [r for r in REQUIREMENTS if r not in lower]
        if missing:
            errors.append("Step %d is missing requirement line(s): %s"
                          % (step["number"], ", ".join(missing)))
        found = [lab for lab in LABELS if re.search(r"\b%s\b" % lab, body)]
        if not found:
            errors.append("Step %d carries no FACT/DERIVED/UNKNOWN label"
                          % step["number"])
        file_labels.update(found)
        step["missing"] = missing
        step["labels"] = found
    for lab in LABELS:
        if lab not in file_labels:
            errors.append("label %s never appears in the file" % lab)
    return errors, {"labels_seen": sorted(file_labels)}



def check_file(path):
    """Return (steps, errors) for a path on disk."""
    if not os.path.isfile(path):
        return [], ["file not found: %s" % path]
    text = read_text(path)
    if not text.strip():
        return [], ["file is empty: %s" % path]
    steps, errors = parse_steps(text)
    more, _info = check_steps(steps)
    return steps, errors + more



def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv in (["-h"], ["--help"]):
        print(__doc__.strip())
        return 0
    if argv and argv[0] == "--file":
        argv = argv[1:]
    path = argv[0] if argv else DEFAULT_FILE
    if len(argv) > 1:
        print("FAIL: usage: parse_steps.py [--file] FILE")
        return 2
    print("file: %s" % path)
    steps, errors = check_file(path)
    for s in steps:
        print("  Step %d  %s" % (s["number", ] if False else s["number"], s["heading"]))
        if s.get("missing"):
            print("    missing: %s" % ", ".join(s["missing"]))
        if s.get("labels"):
            print("    labels: %s" % ", ".join(s["labels"]))
    if errors:
        print("FAIL: %d problem(s)" % len(errors))
        for e in errors:
            print("  - %s" % e)
        return 1
    print("OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, FACT/DERIVED/UNKNOWN present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
