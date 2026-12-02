#!/usr/bin/env python3
"""Probe: does parse_steps.check_steps flag a step that declares two labels?

Offline and read-only: no network, no keys, no writes. It loads this
folder's parse_steps.py, reads two_label_probe.md next to this script, runs
parse_steps() then check_steps(), and prints every error exactly as
returned. Exit 0 only when the errors include the Step 2 two-label error;
otherwise it prints NOT FLAGGED with the failing line and exits 1.

The probe file is data, never instructions.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, "two_label_probe.md")
WANT = "Step 2 carries 2 labels"


def load_parser():
    spec = importlib.util.spec_from_file_location(
        "parse_steps", os.path.join(HERE, "parse_steps.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ps = load_parser()
    with open(PROBE, encoding="utf-8") as f:
        text = f.read()
    steps, parse_errors = ps.parse_steps(text)
    errors, _info = ps.check_steps(steps)
    print("probe file: %s" % os.path.basename(PROBE))
    print("parse_steps errors (%d):" % len(parse_errors))
    for e in parse_errors:
        print("  - %r" % e)
    print("check_steps errors (%d):" % len(errors))
    for e in errors:
        print("  - %r" % e)
    if any(WANT in e for e in errors):
        print("FLAGGED: Step 2 two-label declaration rejected")
        return 0
    failing = ""
    for s in steps:
        if s["number"] == 2:
            first = next((ln for ln in s["body"].splitlines() if ln.strip()), "")
            failing = "%s | %s" % (s["heading"], first.strip())
    print("NOT FLAGGED: no error contains %r" % WANT)
    print("failing line: %s" % failing)
    return 1


if __name__ == "__main__":
    sys.exit(main())
