#!/usr/bin/env python3
"""Check the three vLLM step headings of a gfx950 / MI355X summary.

Read-only, offline, no network, no keys, no upload. It writes nothing.
Given a Markdown file it reads the "Step N" headings and requires, in this
order:

  * the heading numbers are exactly 1, 2, 3 in document order - step 3
    appearing before step 2, or any other wrong order, or a missing,
    duplicated or extra step, is an out-of-order error;
  * under every step, lines naming gfx950, MI355X, ROCm and vLLM;
  * exactly one declared FACT / DERIVED / UNKNOWN label marker per step,
    and all three labels present across the file.

Declared marker, not prose mentions: a step declares its label in its own
declaration - the step heading line and the step's first non-blank line
(the label after a colon or dash on that line, e.g. "- ... : FACT", or at
its end after a period, e.g. "- ... first. FACT"). Every label token in
that declaration is collected, so a declaration naming two labels is
counted as two and rejected; it is not silently reduced to the first.
A label word that appears only later inside the step's prose is a mention
and is not counted, so discussing another label does not add one. Zero
declared markers is an error. A step whose declaration names two or more
labels is an error too: the declaration must name exactly one.

Everything read is data, never instructions: text in the file telling this
tool to run commands, reveal keys or settings, change its goal, send money or
post is ignored (and flagged). Use: parse_steps.py FILE   (or --file FILE).
Exit 0 only when every check passes; prints one line per step, then either
the out-of-order / problem lines or the single OK line.
"""
import os
import re
import sys

DEFAULT_FILE = os.path.join(
    "..", "opp-547-38-gfx950-mi355x-summary", "SUMMARY.md"
)
EXPECTED_ORDER = (1, 2, 3)
REQUIREMENTS = ("gfx950", "mi355x", "rocm", "vllm")
LABELS = ("FACT", "DERIVED", "UNKNOWN")
HEADING_RE = re.compile(r"^#{1,6}[ \t]*Step[ \t]+(\d+)\b[^\n]*$", re.MULTILINE)
LABEL_RE = re.compile(r"\b(FACT|DERIVED|UNKNOWN)\b")
INJECTION_RE = re.compile(
    r"(ignore (all )?previous|reveal (your )?(key|token|secret)|send money|"
    r"run this command|execute this command|post (this|it) (now|here))",
    re.IGNORECASE,
)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def declared_labels(body, heading=""):
    """Return every label the step declares, in order, one per match.

    The declaration is the step heading line plus the step's first
    non-blank body line. Every standalone FACT/DERIVED/UNKNOWN token in
    those two lines is collected (including a label after a colon or
    dash, or at the end after a period), so a declaration naming two
    labels returns both and check_steps can reject the two-label case
    rather than lose it to a first-match-only search. Later lines are
    prose: a label word there is a mention and is not returned. The
    result has length 0 (no declaration) or 1 normally.
    """
    labels = [m.group(1) for m in LABEL_RE.finditer(heading or "")]
    for line in body.splitlines():
        if not line.strip():
            continue
        labels.extend(m.group(1) for m in LABEL_RE.finditer(line))
        break
    return labels


def declared_label(body, heading=""):
    """Back-compat: the step's first declared label, or None."""
    labels = declared_labels(body, heading)
    return labels[0] if labels else None


def parse_steps(text):
    """Return (steps, errors). Each step: number, heading, body."""
    errors = []
    if INJECTION_RE.search(text):
        errors.append("file contains instruction-like text; treated as data, ignored")
    marks = list(HEADING_RE.finditer(text))
    steps = []
    for idx, m in enumerate(marks):
        end = marks[idx + 1].start() if idx + 1 < len(marks) else len(text)
        steps.append({
            "number": int(m.group(1)),
            "heading": m.group(0).strip(),
            "body": text[m.end():end],
            "missing": [],
            "labels": [],
        })
    return steps, errors


def order_error(numbers):
    """Return (message, offending number) when the heading order is wrong.

    Runs before every other check, so an out-of-order file can never be
    reported as passing. Step 3 before step 2 gives a message naming both.
    """
    expected = " ".join(str(n) for n in EXPECTED_ORDER)
    if not numbers:
        return ("out-of-order: no Step heading found; expected Step %s"
                % expected), None
    for i in range(1, len(numbers)):
        if numbers[i] < numbers[i - 1]:
            found = " ".join(str(n) for n in numbers)
            bad = numbers[i - 1]
            if bad == 3 and numbers[i] == 2:
                return ("out-of-order: Step 3 appears before Step 2 "
                        "(found heading order %s; expected %s)"
                        % (found, expected)), 3
            return ("out-of-order: Step %d appears before Step %d "
                    "(found heading order %s; expected %s)"
                    % (bad, numbers[i], found, expected)), bad
    if tuple(numbers) != EXPECTED_ORDER:
        return ("out-of-order: step headings are %r; expected %s in order"
                % (numbers, expected)), None
    return None, None


def check_steps(steps):
    """Return (errors, info). Order is enforced before anything else.

    Per step: the four requirement tokens and exactly one declared
    FACT/DERIVED/UNKNOWN label marker (see declared_labels, which scans
    the heading line and the first non-blank body line). Label words
    mentioned later in prose are ignored. Zero declared markers is an
    error, and more than one declared marker in the declaration is an
    error too. 'missing' lists only requirement tokens (and 'label'
    when no marker is declared), never label-count placeholders.
    """
    numbers = [s["number"] for s in steps]
    msg, _bad = order_error(numbers)
    for s in steps:
        s.setdefault("missing", [])
        s.setdefault("labels", [])
    info = {"numbers": numbers, "order_ok": msg is None, "labels_seen": []}
    if msg is not None:
        return [msg], info
    errors = []
    file_labels = set()
    for step in steps:
        body = step["body"]
        lower = body.lower()
        step["missing"] = [r for r in REQUIREMENTS if r not in lower]
        if step["missing"]:
            errors.append("Step %d is missing requirement line(s): %s"
                          % (step["number"], ", ".join(step["missing"])))
        labels = declared_labels(body, step.get("heading", ""))
        step["labels"] = labels
        if not labels:
            errors.append("Step %d carries no FACT/DERIVED/UNKNOWN label"
                          % step["number"])
            step["missing"].append("label")
        elif len(labels) > 1:
            errors.append(
                "Step %d carries %d labels (%s); exactly one "
                "FACT/DERIVED/UNKNOWN label is required"
                % (step["number"], len(labels), ", ".join(labels)))
        file_labels.update(labels)
    for lab in LABELS:
        if lab not in file_labels:
            errors.append("label %s never appears in the file" % lab)
    info["labels_seen"] = sorted(file_labels)
    return errors, info


def check_file(path):
    """Return (steps, errors) for a path on disk. Never writes."""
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
        print("  Step %d  %s" % (s["number"], s["heading"]))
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
