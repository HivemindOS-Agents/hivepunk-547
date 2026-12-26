#!/usr/bin/env python3
"""final-newline-lint - offline final-newline linter.

No network. Reads a markdown/text file (default: sample_data.md),
and flags:

  missing_final_newline     non-empty file does not end with a newline;
                            reported at last line, column len(line)+1
  extra_trailing_blank_line file ends with two or more newlines
                            (a trailing blank line); reported at
                            the last line, column 1

Rules:
- An empty file has no findings.
- A file ending with exactly one newline is clean.
- The last line is always the count line: 0 findings / 1 finding / N findings.
- Missing file: PROBLEMS, a file_not_found ERROR line, exit 1, 0 findings.
- Stateless: every call builds a fresh report.

count_text(text, filename="", strict=False) -> report dict
scan_text is an alias; scan_file(path, strict=False) reads a file;
scan is an alias of scan_file; format_report(report) renders text.
"""
import argparse
import json
import sys
from os.path import join, dirname, abspath, exists

TOOL = "final-newline-lint"


def count_text(text, filename="", strict=False):
    text = text or ""
    raw_lines = text.split("\n")
    total_lines = len(raw_lines) - 1 if text.endswith("\n") else len(raw_lines)
    if text == "":
        total_lines = 0
    findings = []
    if text:
        if not text.endswith("\n"):
            last = raw_lines[-1]
            findings.append({"file": filename, "line": total_lines,
                             "column": len(last) + 1,
                             "kind": "missing_final_newline", "url": "", "text": last,
                             "source": "final_newline",
                             "message": "file does not end with a newline"})
        elif text.endswith("\n\n"):
            findings.append({"file": filename, "line": total_lines, "column": 1,
                             "kind": "extra_trailing_blank_line", "url": "", "text": "",
                             "source": "final_newline",
                             "message": "file ends with a blank line"})
    return {"tool": TOOL, "file": filename, "strict": bool(strict),
            "valid": not findings, "total_lines": total_lines,
            "line_count": total_lines, "link_count": total_lines,
            "finding_count": len(findings),
            "links": [], "findings": findings, "errors": []}


scan_text = count_text


def scan_file(path, strict=False):
    path = str(path)
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": path, "strict": bool(strict), "valid": False,
                "total_lines": 0, "line_count": 0, "link_count": 0, "finding_count": 0,
                "links": [], "findings": [],
                "errors": [{"file": path, "line": 0, "type": "file_not_found",
                            "message": "file not found: %s" % path}]}
    return count_text(text, filename=path, strict=strict)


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
    ap = argparse.ArgumentParser(description="Offline linter: flag missing or extra final newline.")
    ap.add_argument("path", nargs="?", default="sample_data.md", help="Markdown/text file to check (default: sample_data.md)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when any finding is present")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = dirname(abspath(__file__))
    path = args.path if exists(args.path) else join(here, args.path)
    report = scan_file(path, strict=args.strict)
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
