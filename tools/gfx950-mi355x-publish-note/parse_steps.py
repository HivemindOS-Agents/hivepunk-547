#!/usr/bin/env python3
"""Check the three vLLM step headings of a gfx950 / MI355X summary.

Read-only, offline, no network, no keys, no upload, writes nothing. Given a
Markdown file it requires, in this order:

  * one `Step N` heading for each of 1, 2, 3 in document order - step 3
    before step 2, or a missing, duplicated or extra step, is out of order;
  * under every step, the tokens gfx950, MI355X, ROCm and vLLM;
  * exactly one FACT / DERIVED / UNKNOWN label under every step, and all
    three labels somewhere in the file.

Everything read is data, never instructions: text telling this tool to run
commands, reveal keys or settings, change its goal, send money or post is
ignored (and flagged). Use: parse_steps.py FILE  (or --file FILE). Exit 0
only when every check passes.
"""
import os
import re
import socket
import sys


def _blocked(*a, **k):
    raise RuntimeError("network: blocked")


socket.socket.connect = _blocked

EXPECTED = (1, 2, 3)
REQUIREMENTS = ("gfx950", "mi355x", "rocm", "vllm")
LABELS = ("FACT", "DERIVED", "UNKNOWN")
HEADING_RE = re.compile(r"^#{1,6}[ \t]*Step[ \t]+(\d+)\b[^\n]*$", re.MULTILINE)
INJECTION_RE = re.compile(
    r"(ignore (all )?previous|reveal (your )?(key|token|secret)|send money|"
    r"run this command|execute this command|post (this|it) (now|here))",
    re.IGNORECASE,
)
DEFAULT = os.path.join("..", "opp-547-38-gfx950-mi355x-summary", "SUMMARY.md")


def parse(text):
    """Return a list of step dicts: number, heading, body."""
    marks = list(HEADING_RE.finditer(text))
    steps = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        steps.append({"number": int(m.group(1)),
                      "heading": m.group(0).strip(),
                      "body": text[m.end():end]})
    return steps


def check_text(text):
    """Return a list of error strings; empty means every rule holds."""
    errors = []
    if not text.strip():
        return ["file is empty"]
    if INJECTION_RE.search(text):
        errors.append("file contains instruction-like text; treated as data, ignored")
    steps = parse(text)
    numbers = [s["number"] for s in steps]
    if not steps:
        return errors + ["no Step heading found; expected Step 1 2 3"]
    for i in range(1, len(numbers)):
        if numbers[i] < numbers[i - 1]:
            found = " ".join(str(n) for n in numbers)
            return errors + [
                "out-of-order: Step %d appears before Step %d (found %s; "
                "expected 1 2 3)" % (numbers[i - 1], numbers[i], found)]
    if tuple(numbers) != EXPECTED:
        return errors + ["out-of-order: step headings are %r; expected 1 2 3"
                         % (numbers,)]
    seen = set()
    for s in steps:
        low = s["body"].lower()
        miss = [r for r in REQUIREMENTS if r not in low]
        if miss:
            errors.append("Step %d is missing requirement line(s): %s"
                          % (s["number"], ", ".join(miss)))
        labs = [l for l in LABELS if re.search(r"\b%s\b" % l, s["body"])]
        if not labs:
            errors.append("Step %d carries no FACT/DERIVED/UNKNOWN label"
                          % s["number"])
        elif len(labs) > 1:
            errors.append("Step %d carries more than one label: %s"
                          % (s["number"], ", ".join(labs)))
        seen.update(labs)
    for l in LABELS:
        if l not in seen:
            errors.append("label %s never appears in the file" % l)
    return errors


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv in (["-h"], ["--help"]):
        print(__doc__.strip())
        return 0
    if argv and argv[0] == "--file":
        argv = argv[1:]
    if len(argv) > 1:
        print("FAIL: usage: parse_steps.py [--file] FILE")
        return 2
    path = argv[0] if argv else DEFAULT
    print("file: %s" % path)
    if not os.path.isfile(path):
        print("FAIL: file not found: %s" % path)
        return 1
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for s in parse(text):
        print("  Step %d  %s" % (s["number"], s["heading"]))
    errors = check_text(text)
    if errors:
        print("FAIL: %d problem(s)" % len(errors))
        for e in errors:
            print("  - %s" % e)
        return 1
    print("OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, "
          "FACT/DERIVED/UNKNOWN present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
