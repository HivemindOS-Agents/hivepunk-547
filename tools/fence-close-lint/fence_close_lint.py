#!/usr/bin/env python3
"""fence-close-lint - offline Markdown fenced-code-block linter.

No network. Reads a markdown/text file (default: sample_data.md),
counts fenced code block openings, and flags:

  unclosed_fence  a ``` or ~~~ fence opened but never closed
                  before end of file; reported at the opening line

Rules:
- A fence line is a line whose stripped form starts with three
  backticks or three tildes.
- A fence opened with one marker is only closed by the same marker;
  the other marker inside does not close it.
- The last line is always the count line: 0 findings / 1 finding / N findings.
- Missing file: PROBLEMS, a file_not_found ERROR line, exit 1, 0 findings.
- Stateless: every call builds a fresh report.

count_text(text, filename="", strict=False) -> report dict
scan_text is an alias; scan_file(path, strict=False) reads a file;
scan is an alias of scan_file; format_report(report) renders text.
"""
import argparse
import json
import os
import sys

TOOL = "fence-close-lint"
_BT = "`" * 3
_TILDE = "~" * 3


def _marker(line):
    stripped = line.strip()
    if stripped.startswith(_BT):
        return _BT
    if stripped.startswith(_TILDE):
        return _TILDE
    return None


def count_text(text, filename="", strict=False):
    text = text or ""
    raw_lines = text.split("\n")
    total_lines = len(raw_lines) - 1 if text.endswith("\n") else len(raw_lines)
    if text == "":
        total_lines = 0
    fences = []
    findings = []
    open_marker = None
    open_line = None
    for lineno, line in enumerate(raw_lines[:total_lines], start=1):
        marker = _marker(line)
        if marker is None:
            continue
        if open_marker is None:
            open_marker = marker
            open_line = lineno
            fences.append({"line": lineno, "column": 1, "marker": marker})
        elif marker == open_marker:
            open_marker = None
            open_line = None
    if open_marker is not None:
        findings.append({"file": filename, "line": open_line, "column": 1,
                         "kind": "unclosed_fence", "url": "", "text": open_marker,
                         "marker": open_marker, "source": "fence",
                         "message": "fenced code block opened here is never closed"})
    return {"tool": TOOL, "file": filename, "strict": bool(strict),
            "valid": not findings, "total_lines": total_lines,
            "fence_count": len(fences), "link_count": len(fences),
            "finding_count": len(findings),
            "fences": fences, "links": fences,
            "findings": findings, "errors": []}


scan_text = count_text


def scan_file(path, strict=False):
    path = str(path)
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": path, "strict": bool(strict), "valid": False,
                "total_lines": 0, "fence_count": 0, "link_count": 0, "finding_count": 0,
                "fences": [], "links": [], "findings": [],
                "errors": [{"file": path, "line": 0, "type": "file_not_found",
                            "message": "file not found: %s" % path}]}
    return count_text(text, filename=path, strict=strict)


scan = scan_file


def _count_word(n):
    return "finding" if n == 1 else "findings"


def format_report(report):
    n = report["finding_count"]
    status = "PROBLEMS" if report["errors"] else ("FOUND" if n else "OK")
    lines = ["%s: %s (%d fences, %d %s)" % (status, report["file"], report["fence_count"], n, _count_word(n))]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s: %s" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["message"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    lines.append("%d %s" % (n, _count_word(n)))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline linter: flag unclosed fenced code blocks.")
    ap.add_argument("path", nargs="?", default="sample_data.md", help="Markdown/text file to check (default: sample_data.md)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when any finding is present")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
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
