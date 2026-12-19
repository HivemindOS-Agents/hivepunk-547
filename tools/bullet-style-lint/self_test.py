#!/usr/bin/env python3
"""Self-test for bullet_style_lint. Run: python3 self_test.py (no args, offline)."""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bullet_style_lint as lint

F = chr(96) * 3
T = "~" * 3


def run_cli(args):
    return subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "bullet_style_lint.py")] + args, capture_output=True, text=True)


def write(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    return p


def check(cond, label):
    if not cond:
        raise AssertionError(label)
    print("pass:", label)


def main():
    # function-level: single marker clean
    check(lint.find_mixed_bullets("- a\n- b\n  - nested\n") == [], "single - clean")
    check(lint.find_mixed_bullets("") == [], "empty clean")
    check(lint.find_mixed_bullets("---\n***\n___\n") == [], "horizontal rules not bullets")
    # mixed: only differing markers after first flagged
    issues = lint.find_mixed_bullets("- a\n* b\n+ c\n- d\n")
    check(len(issues) == 2, "mixed -/*/+ flags 2")
    check([i["line"] for i in issues] == [2, 3], "mixed lines 2,3")
    check(issues[0]["marker"] == "*" and issues[0]["expected"] == "-", "mixed marker/expected")
    check(issues[0]["column"] == 1, "column 1-based")
    # fenced code ignored (backtick and tilde), fence closes
    fenced = "- a\n" + F + "\n* inside\n+ inside\n" + F + "\n- b\n"
    check(lint.find_mixed_bullets(fenced) == [], "backtick fence ignored")
    fenced2 = "* a\n" + T + "python\n- inside\n" + T + "\n* b\n"
    check(lint.find_mixed_bullets(fenced2) == [], "tilde fence ignored")
    after = "- a\n" + F + "\n* inside\n" + F + "\n* outside\n"
    iss = lint.find_mixed_bullets(after)
    check(len(iss) == 1 and iss[0]["line"] == 5, "mixed after fence closes flagged")
    # CLI on temp files
    with tempfile.TemporaryDirectory() as tmp:
        clean = write(tmp, "clean.md", "- a\n- b\n")
        r = run_cli([clean])
        check(r.returncode == 0, "CLI clean exit 0")
        mixed = write(tmp, "mixed.md", "- a\n* b\n")
        r = run_cli([mixed])
        check(r.returncode == 1, "CLI mixed exit 1")
        check("mixed.md:2:1" in r.stdout, "CLI mixed location in output")
        r = run_cli(["--json", mixed])
        check(r.returncode == 1, "CLI --json mixed exit 1")
        payload = json.loads(r.stdout)
        check(payload["ok"] is False and len(payload["issues"]) == 1, "--json issues")
        check(payload["issues"][0]["marker"] == "*", "--json marker")
        r = run_cli(["--json", clean])
        check(r.returncode == 0 and json.loads(r.stdout)["ok"] is True, "--json clean")
        missing = os.path.join(tmp, "nope.md")
        r = run_cli([missing])
        check(r.returncode == 2, "CLI missing exit 2")
        r = run_cli([tmp])
        check(r.returncode == 2, "CLI directory exit 2")
        r = run_cli([mixed, missing])
        check(r.returncode == 2, "CLI unreadable priority over issues (2)")
        bad = os.path.join(tmp, "bad.md")
        with open(bad, "wb") as fh:
            fh.write(b"\xff\xfe invalid")
        r = run_cli([bad])
        check(r.returncode == 2, "CLI non-UTF8 exit 2")
        r = run_cli([])
        check(r.returncode == 2, "CLI no args exit 2")
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
