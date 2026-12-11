#!/usr/bin/env python3
"""line-length-lint - offline maximum line length checker.

No network, stdlib only. Reports each line longer than the
maximum length (default 80 characters), with file, line,
1-based column of the first character beyond the maximum,
count of excess characters, the full line length,
and kind too_long_line. A line exactly at the maximum
passes. A tab counts as one character. With the strict
flag exit 1 when a finding is found; without it findings
are printed but exit stays 0 unless the file is missing.
The json flag emits the full report dict.
"""
import argparse, json, os, sys
TOOL = "line-length-lint"
DEFAULT_MAX = 80

def scan_text(text, filename="", max_length=DEFAULT_MAX, strict=False):
    findings = []
    for lineno, raw in enumerate((text or "").splitlines(), 1):
        length = len(raw)
        if length <= max_length:
            continue
        findings.append({"file": filename, "line": lineno, "column": max_length + 1, "count": length - max_length, "kind": "too_long_line", "length": length, "max_length": max_length, "text": raw})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "max_length": max_length, "finding_count": len(findings), "findings": findings, "errors": []}

def scan_file(path, max_length=DEFAULT_MAX, strict=False):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "max_length": max_length, "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), max_length=max_length, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d length=%d max=%d %s" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"], f["length"], f["max_length"], f["text"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline line length checker: report lines longer than a maximum.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--max", type=int, default=DEFAULT_MAX, dest="max_length", help="Maximum allowed line length (default: 80)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a line is too long")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    if args.max_length < 1:
        ap.error("--max must be at least 1")
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, max_length=args.max_length, strict=args.strict)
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
