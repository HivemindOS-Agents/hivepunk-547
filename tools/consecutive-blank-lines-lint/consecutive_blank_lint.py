#!/usr/bin/env python3
"""consecutive-blank-lint - offline consecutive blank line linter.

No network. Reads a markdown/text file (default: sample_data.md)
and flags:

  consecutive_blank_line  the 2nd and later line of a run of blank
                          lines (empty or whitespace-only), column 1;
                          one finding per extra blank line

Rules:
- A single blank line between content is clean (maximum=1).
- Blank lines inside fenced code blocks (``` or ~~~ fences) are
  exempt and reset the run.
- The last line is always the count line: 0 findings / 1 finding / N findings.
- Missing file: PROBLEMS, a file_not_found ERROR line, exit 1, 0 findings.
- Stateless: every call builds a fresh report.

count_text(text, filename="", strict=False, maximum=1) -> report dict
scan_text is an alias; scan_file(path, strict=False, maximum=1) reads a file;
scan is an alias of scan_file; format_report(report) renders text.
"""
import argparse
import json
import os
import sys

TOOL = "consecutive-blank-lint"
BT = chr(96) * 3
TL = "~" * 3


def _is_fence(stripped):
    return stripped.startswith(BT) or stripped.startswith(TL)


def count_text(text, filename="", strict=False, maximum=1):
    text = text or ""
    raw_lines = text.split("\n")
    total_lines = len(raw_lines) - 1 if text.endswith("\n") else len(raw_lines)
    if text == "":
        total_lines = 0
    findings = []
    blank_count = 0
    run = 0
    in_fence = False
    for lineno, line in enumerate(raw_lines[:total_lines], start=1):
        stripped = line.lstrip()
        if in_fence:
            if _is_fence(stripped):
                in_fence = False
                run = 0
            continue
        if _is_fence(stripped):
            in_fence = True
            run = 0
            continue
        if line.strip() == "":
            blank_count += 1
            run += 1
            if run > maximum:
                findings.append({"file": filename, "line": lineno, "column": 1,
                                 "kind": "consecutive_blank_line", "url": "", "text": line,
                                 "source": "blank_run",
                                 "message": "more than one consecutive blank line"})
        else:
            run = 0
    return {"tool": TOOL, "file": filename, "strict": bool(strict),
            "valid": not findings, "total_lines": total_lines,
            "line_count": total_lines, "blank_line_count": blank_count,
            "blank_count": blank_count, "maximum": maximum,
            "finding_count": len(findings),
            "links": [], "findings": findings, "errors": []}


scan_text = count_text


def scan_file(path, strict=False, maximum=1):
    path = str(path)
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": path, "strict": bool(strict), "valid": False,
                "total_lines": 0, "line_count": 0, "blank_line_count": 0,
                "blank_count": 0, "maximum": maximum, "finding_count": 0,
                "links": [], "findings": [],
                "errors": [{"file": path, "line": 0, "type": "file_not_found",
                            "message": "file not found: %s" % path}]}
    return count_text(text, filename=path, strict=strict, maximum=maximum)


scan = scan_file


def _count_word(n):
    return "finding" if n == 1 else "findings"


def format_report(report):
    n = report["finding_count"]
    status = "PROBLEMS" if report["errors"] else ("FOUND" if n else "OK")
    lines = ["%s: %s (%d lines, %d %s)" % (status, report["file"], report["total_lines"], n, _count_word(n))]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s: %s" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["message"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    lines.append("%d %s" % (n, _count_word(n)))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline linter: flag multiple consecutive blank lines.")
    ap.add_argument("path", nargs="?", default="sample_data.md", help="Markdown/text file to check (default: sample_data.md)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when any finding is present")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--maximum", type=int, default=1, help="Maximum consecutive blank lines allowed (default: 1)")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, strict=args.strict, maximum=args.maximum)
    report["file"] = args.path
    for f in report["findings"]:
        f["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if report["errors"]:
        return 1
    if args.strict and report["finding_count"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
