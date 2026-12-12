#!/usr/bin/env python3
"""duplicate-line-lint - offline duplicate line checker.

No network, stdlib only. Reports each repeated
non-blank line after its first occurrence, once per
repeat, with file, 1-based line of the repeat,
column 1, count = occurrence number (2 for the
second occurrence), first_line = line of the first
occurrence, and kind duplicate_line. Blank lines
(empty or whitespace-only) are ignored. Lines are
compared exactly unless the ignore-case flag is set
(comparison is then lower-cased; leading/trailing
spaces still matter). Clean text and empty text
pass. With strict exit 1 when a finding is found;
without it findings are printed but exit stays 0
unless the file is missing. The json flag emits
the full report dict.

scan_text is stateless: only local variables and a
fresh findings list per call, so repeated scans of
the same text return identical results.
"""
import argparse, json, os, sys
TOOL = "duplicate-line-lint"

def scan_text(text, filename="", ignore_case=False, strict=False):
    findings = []
    text = text or ""
    ignore_case = bool(ignore_case)
    seen = {}
    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.strip() == "":
            continue
        key = line.lower() if ignore_case else line
        if key in seen:
            first_line, count = seen[key]
            count += 1
            seen[key] = (first_line, count)
            findings.append({"file": filename, "line": lineno, "column": 1, "count": count, "kind": "duplicate_line", "first_line": first_line, "ignore_case": ignore_case})
        else:
            seen[key] = (lineno, 1)
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "ignore_case": ignore_case, "finding_count": len(findings), "findings": findings, "errors": []}

def scan_file(path, ignore_case=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "ignore_case": bool(ignore_case), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), ignore_case=ignore_case, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline duplicate line checker: report repeated non-blank lines.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--ignore-case", action="store_true", dest="ignore_case", help="Compare lines case-insensitively")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when duplicate lines are found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, ignore_case=args.ignore_case, strict=args.strict)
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
