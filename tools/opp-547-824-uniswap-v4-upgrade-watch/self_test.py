#!/usr/bin/env python3
"""Self-test for opp-547-38-gfx950-mi355x-summary. No arguments, no network.

Checks this folder's SUMMARY.md against the step rules: headings Step 1, 2, 3
in that order; gfx950, MI355X, ROCm and vLLM under every step; a FACT,
DERIVED or UNKNOWN label under every step, all three labels in the file. Then
checks that deliberately bad samples (out of order, missing token, no label,
empty) are rejected. Reads only, writes nothing, exits 0 only when every
check passes.
"""
import os
import re
import socket
import sys


def _blocked(*a, **k):
    raise RuntimeError("network: blocked")


socket.socket.connect = _blocked
print("network: blocked (socket.connect raises)")

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "SUMMARY.md")
REQ = ("gfx950", "mi355x", "rocm", "vllm")
LABELS = ("FACT", "DERIVED", "UNKNOWN")
HEAD = re.compile(r"^#{1,6}[ \t]*Step[ \t]+(\d+)\b[^\n]*$", re.MULTILINE)

GOOD = (
    "# sample\n\n## Step 1 - a\n\n- gfx950 MI355X ROCm vLLM. FACT\n\n"
    "## Step 2 - b\n\n- gfx950 MI355X ROCm vLLM. DERIVED\n\n"
    "## Step 3 - c\n\n- gfx950 MI355X ROCm vLLM. UNKNOWN\n"
)
OOO = GOOD.replace("## Step 2 - b", "## Step 3 - b").replace(
    "## Step 3 - c", "## Step 2 - c")
MISS = GOOD.replace("- gfx950 MI355X ROCm vLLM. DERIVED",
                    "- gfx950 ROCm vLLM. DERIVED")
NOLAB = GOOD.replace("FACT", "checked").replace(
    "DERIVED", "implied").replace("UNKNOWN", "open")


def parse(text):
    marks = list(HEAD.finditer(text))
    steps = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        steps.append({"n": int(m.group(1)), "body": text[m.end():end]})
    return steps


def check(text):
    steps = parse(text)
    nums = [s["n"] for s in steps]
    if nums != [1, 2, 3]:
        return steps, ["out-of-order: found %r; expected [1, 2, 3]" % (nums,)]
    errs = []
    seen = set()
    for s in steps:
        low = s["body"].lower()
        miss = [r for r in REQ if r not in low]
        if miss:
            errs.append("Step %d is missing requirement line(s): %s"
                        % (s["n"], ", ".join(miss)))
        labs = [l for l in LABELS if re.search(r"\b%s\b" % l, s["body"])]
        if not labs:
            errs.append("Step %d carries no FACT/DERIVED/UNKNOWN label"
                        % s["n"])
        seen.update(labs)
    for l in LABELS:
        if l not in seen:
            errs.append("label %s never appears in the file" % l)
    return steps, errs


def main():
    bad = []

    def need(cond, msg):
        if not cond:
            bad.append(msg)
            sys.stderr.write("FAIL: %s\n" % msg)

    _s, e = check(GOOD)
    need(e == [], "good sample is clean: %r" % (e,))
    need([x["n"] for x in parse(GOOD)] == [1, 2, 3], "good sample reads 1 2 3")
    _s, e = check(OOO)
    need(any("out-of-order" in x for x in e),
         "step 3 before step 2 is rejected: %r" % (e,))
    _s, e = check(MISS)
    need(any("missing requirement" in x and "mi355x" in x for x in e),
         "a step dropping MI355X is rejected: %r" % (e,))
    _s, e = check(NOLAB)
    need(len([x for x in e if "no FACT/DERIVED/UNKNOWN" in x]) == 3,
         "unlabelled steps are rejected: %r" % (e,))
    _s, e = check("")
    need(bool(e), "empty text is rejected")
    text = None
    if os.path.isfile(TARGET):
        with open(TARGET, encoding="utf-8") as f:
            text = f.read()
    need(text is not None, "SUMMARY.md sits next to this file")
    if text is not None:
        _s, e = check(text)
        print("REAL_SUMMARY: %s" % ("PASS" if not e else "FAIL"))
        for x in e:
            print("  %s" % x)
        need(e == [], "SUMMARY.md obeys the rules: %r" % (e,))
    if bad:
        print("self-test: %d check(s) failed" % len(bad))
        return 1
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
