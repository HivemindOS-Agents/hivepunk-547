#!/usr/bin/env python3
"""final-newline-lint - offline final newline checker.

No network, stdlib only. Reports a non-empty text file that
does not end with a newline character, with file, line,
1-based column just past the last character, count 1 and
kind missing_final_newline. Empty files and files ending
with LF or CRLF pass. With --strict exit 1 when a finding
is found; without it findings are printed but exit stays 0
unless the file is missing. --json emits the full report.
"""
import argparse, json, os, sys
TOOL = "final-newline-lint"
def scan_text(text, filename="", strict=False):
    findings = []
    text = text or ""
    if text and not text.endswith("\n"):
        lines = text.splitlines()
        last = lines[-1] if lines else ""
        findings.append({"file": filename, "line": len(lines) or 1, "column": len(last) + 1, "count": 1, "kind": "missing_final_newline", "text": last})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "finding_count": len(findings), "findings": findings, "errors": []}
def scan_file(path, strict=False):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), strict=strict)
def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d %s" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"], f["text"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)
def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline final newline checker: report files with no newline at end of file.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a missing final newline is found")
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
