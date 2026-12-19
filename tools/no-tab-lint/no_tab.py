#!/usr/bin/env python3
"""no_tab: flag tab characters in text files (file, line, column).

Exit codes: 0 clean, 1 tabs found, 2 a file was unreadable.
Offline; reads only the files named on the command line.
"""
import argparse
import json
import sys


def find_tabs(text, allow_tabs=False):
    """Return a list of (line, column) for each tab, both 1-based.

    Lines are split on "\n" only (a trailing "\r" is ignored), so line
    numbers match what editors show. Column counts characters, not
    display width.

    If allow_tabs is True, tabs in leading indentation (only spaces and
    tabs before them on the line) are not reported.
    """
    found = []
    for lineno, line in enumerate(text.split("\n"), start=1):
        if line.endswith("\r"):
            line = line[:-1]
        leading = True
        for idx, ch in enumerate(line):
            if ch == "\t":
                if not (allow_tabs and leading):
                    found.append((lineno, idx + 1))
            elif ch != " ":
                leading = False
    return found


def check_file(path, allow_tabs=False):
    """Return (issues, error). issues is a list of dicts; error is a
    string if the file could not be read as UTF-8, else None."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
        text = data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [], "%s: %s" % (type(exc).__name__, exc)
    issues = [
        {"file": path, "line": ln, "column": col}
        for ln, col in find_tabs(text, allow_tabs=allow_tabs)
    ]
    return issues, None


def build_parser():
    p = argparse.ArgumentParser(
        prog="no_tab.py",
        description="Flag tab characters (file, line, column).",
    )
    p.add_argument("files", nargs="+", help="files to check")
    p.add_argument(
        "--allow-tabs",
        action="store_true",
        help="allow tabs in leading indentation; tabs elsewhere still flagged",
    )
    p.add_argument("--json", action="store_true", help="print JSON")
    return p


def main(argv=None, out=None):
    out = out if out is not None else sys.stdout
    args = build_parser().parse_args(argv)
    all_issues = []
    unreadable = []
    for path in args.files:
        issues, err = check_file(path, allow_tabs=args.allow_tabs)
        if err is not None:
            unreadable.append({"file": path, "error": err})
        else:
            all_issues.extend(issues)
    if unreadable:
        code = 2
    elif all_issues:
        code = 1
    else:
        code = 0
    if args.json:
        out.write(
            json.dumps(
                {
                    "ok": code == 0,
                    "issues": all_issues,
                    "unreadable": unreadable,
                },
                indent=2,
            )
            + "\n"
        )
    else:
        for i in all_issues:
            out.write(
                "%s:%d:%d: tab character\n" % (i["file"], i["line"], i["column"])
            )
        for u in unreadable:
            out.write("%s: unreadable (%s)\n" % (u["file"], u["error"]))
        if code == 0:
            out.write("OK: no tabs found\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
