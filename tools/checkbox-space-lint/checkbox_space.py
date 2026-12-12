#!/usr/bin/env python3
"""checkbox-space-lint - offline Markdown checkbox spacing linter.

No network, stdlib only. Finds checkbox markers
[ ], [x] or [X]. A well-formed marker is preceded
by a list marker (-, * or +) plus exactly one space
(including after any leading indentation) and is
followed by end-of-line or exactly one space
before following text. One checkbox_space finding
is reported per malformed marker, with file,
1-based line, column (1-based position of '['),
count 1, marker, and message. Lines without a
checkbox marker are ignored. Scans are stateless.
A missing file exits 1. Without strict, findings
are printed but exit is 0; with strict, findings
exit 1.
"""
import argparse, json, os, re, sys
TOOL = "checkbox-space-lint"
MARKER_RE = re.compile(r"\[([ xX])\]")
LIST_PREFIX_RE = re.compile(r"^(\s*[-*+] )(\[.*)$")

def count_text(text, filename="", strict=False):
    text = text or ""
    findings = []
    lines = text.splitlines()
    for lineno, line in enumerate(lines, start=1):
        for m in MARKER_RE.finditer(line):
            start = m.start()
            marker = m.group(0)
            problems = []
            prefix = line[:start]
            stripped = prefix.lstrip()
            indent = prefix[:len(prefix)-len(stripped)]
            list_marker = ""
            if stripped[:1] in ("-", "*", "+"):
                list_marker = stripped[0]
            expected_prefix = indent + list_marker + " " if list_marker else None
            if expected_prefix is None or prefix != expected_prefix:
                problems.append("marker must follow a list marker and one space")
            rest = line[m.end():]
            if rest == "":
                pass
            elif rest.startswith(" ") and not rest.startswith("  ") and rest.strip() != "":
                pass
            elif rest.strip() == "":
                problems.append("trailing space after marker")
            else:
                problems.append("marker must be followed by exactly one space before text")
            if problems:
                findings.append({"file": filename, "line": lineno, "column": start+1, "count": 1, "kind": "checkbox_space", "marker": marker, "message": "; ".join(problems)})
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
        lines.append("%s:%d:%d %s x%d (%s: %s)" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"], f["marker"], f["message"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline checkbox spacing linter: report malformed Markdown checkbox markers.")
    ap.add_argument("path", nargs="?", default="sample_data.md", help="Markdown file to check (default: sample_data.md)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a checkbox_space finding is found")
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
