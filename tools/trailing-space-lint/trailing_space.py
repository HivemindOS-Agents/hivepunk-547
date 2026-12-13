#!/usr/bin/env python3
"""trailing-space-lint - offline trailing whitespace linter.

No network, stdlib only. Finds lines ending with
spaces or tabs. One trailing_space finding per
affected line, with file, 1-based line, 1-based
column of the first trailing whitespace character,
count (number of trailing space/tab characters),
kind, found run, and message. Lines without
trailing spaces or tabs report no finding; a
whitespace-only line reports column 1. Empty text
reports zero lines and zero findings. Scans are
stateless. Missing file exits 1. Without strict,
findings print but exit 0; with strict, findings
exit 1.
"""
import argparse, json, os, sys
TOOL = "trailing-space-lint"

def _split_lines(text):
    """Split into lines the way the shipped fixture counts them.

    A text ending in a newline has no extra empty line, and an empty
text has zero lines. Internal newlines and a missing final newline
both keep their line. A trailing whitespace run on the last line is
still counted as its own line (the bug the fixture exposed: 4 lines
reported where the input has 5).
    """
    text = text or ""
    if text == "":
        return []
    lines = text.split("\n")
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines = lines[:-1]
    return [l[:-1] if l.endswith("\r") else l for l in lines]

def count_text(text, filename="", strict=False):
    lines = _split_lines(text)
    findings = []
    for lineno, line in enumerate(lines, start=1):
        stripped = line.rstrip(" \t")
        count = len(line) - len(stripped)
        if count:
            findings.append({"file": filename, "line": lineno, "column": len(stripped) + 1, "count": count, "kind": "trailing_space", "found": line[len(stripped):], "message": "trailing whitespace (%d char(s))" % count})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "total_lines": len(lines), "finding_count": len(findings), "findings": findings, "errors": []}

scan_text = count_text

def scan_file(path, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "total_lines": 0, "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return count_text(text, filename=str(path), strict=strict)

scan = scan_file

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d lines, %d findings)" % (status, report["file"], report["total_lines"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d (%s)" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"], f["message"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline trailing whitespace linter: report lines ending in spaces or tabs.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a trailing_space finding is found")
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
