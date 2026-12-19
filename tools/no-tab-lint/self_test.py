#!/usr/bin/env python3
"""Self-test for no_tab. Offline; run with: python3 self_test.py"""
import io
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import no_tab  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append("%s: got %r, want %r" % (name, got, want))


def run_cli(args):
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "no_tab.py")] + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
    )
    return proc.returncode, proc.stdout


def test_functions():
    check("clean", no_tab.find_tabs("abc\n  def\n"), [])
    check("mid-line", no_tab.find_tabs("a\tb\n"), [(1, 2)])
    check("two tabs", no_tab.find_tabs("\t\t"), [(1, 1), (1, 2)])
    check("crlf", no_tab.find_tabs("a\r\n\tb\r\n"), [(2, 1)])
    text = "\tx\n\ty\tz"
    check(
        "flag all",
        no_tab.find_tabs(text),
        [(1, 1), (2, 1), (2, 3)],
    )
    check("allow leading", no_tab.find_tabs(text, allow_tabs=True), [(2, 3)])
    check(
        "allow ws-only line",
        no_tab.find_tabs("  \t\n", allow_tabs=True),
        [],
    )
    check(
        "mixed leading",
        no_tab.find_tabs(" \t \tq\n", allow_tabs=True),
        [],
    )


def test_check_file(tmp):
    p = os.path.join(tmp, "a.txt")
    with open(p, "wb") as fh:
        fh.write(b"ok\nbad\there\n")
    issues, err = no_tab.check_file(p)
    check("check_file err", err, None)
    check(
        "check_file issues",
        issues,
        [{"file": p, "line": 2, "column": 4}],
    )
    issues, err = no_tab.check_file(os.path.join(tmp, "missing.txt"))
    check("missing issues", issues, [])
    check("missing err set", err is not None, True)
    bad = os.path.join(tmp, "bin.dat")
    with open(bad, "wb") as fh:
        fh.write(b"\xff\xfe\x00\x80")
    issues, err = no_tab.check_file(bad)
    check("non-utf8 err set", err is not None, True)
    issues, err = no_tab.check_file(tmp)
    check("dir err set", err is not None, True)


def test_main_inprocess(tmp):
    p = os.path.join(tmp, "m.txt")
    with open(p, "w", newline="") as fh:
        fh.write("x\ty\n")
    buf = io.StringIO()
    check("main code", no_tab.main([p], out=buf), 1)
    check("main text", (p + ":1:2:") in buf.getvalue(), True)


def test_cli(tmp):
    clean = os.path.join(tmp, "clean.txt")
    with open(clean, "w", newline="") as fh:
        fh.write("hello\n    world\n")
    dirty = os.path.join(tmp, "dirty.txt")
    with open(dirty, "w", newline="") as fh:
        fh.write("a\tb\n")
    lead = os.path.join(tmp, "lead.txt")
    with open(lead, "w", newline="") as fh:
        fh.write("\tindented\n")
    missing = os.path.join(tmp, "nope.txt")

    code, out = run_cli([clean])
    check("cli clean code", code, 0)
    check("cli clean out", "OK" in out, True)

    code, out = run_cli([dirty])
    check("cli dirty code", code, 1)
    check("cli dirty out", (dirty + ":1:2:") in out, True)

    code, out = run_cli([lead])
    check("cli lead code", code, 1)
    code, out = run_cli(["--allow-tabs", lead])
    check("cli allow-tabs lead code", code, 0)
    code, out = run_cli(["--allow-tabs", dirty])
    check("cli allow-tabs mid code", code, 1)

    code, out = run_cli([missing])
    check("cli missing code", code, 2)
    code, out = run_cli([dirty, missing])
    check("cli unreadable beats issues", code, 2)
    code, out = run_cli([tmp])
    check("cli dir code", code, 2)

    code, out = run_cli(["--json", dirty])
    check("cli json code", code, 1)
    try:
        data = json.loads(out)
    except ValueError:
        data = None
    check(
        "cli json body",
        data,
        {
            "ok": False,
            "issues": [{"file": dirty, "line": 1, "column": 2}],
            "unreadable": [],
        },
    )
    code, out = run_cli(["--json", clean])
    check("cli json clean code", code, 0)
    data = json.loads(out)
    check("cli json clean ok", data["ok"], True)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        test_functions()
        test_check_file(tmp)
        test_main_inprocess(tmp)
        test_cli(tmp)
    if FAILS:
        for f in FAILS:
            print("FAIL: " + f)
        print("%d check(s) failed" % len(FAILS))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
