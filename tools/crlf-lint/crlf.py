#!/usr/bin/env python3
"""crlf-lint - offline CRLF line-ending checker.

No network, stdlib only. Reports each line ending
with CRLF once per line, with file, 1-based line,
column of the carriage return, count 1, and kind
crlf_line_end. LF-only lines pass, as do CR-only
lines (they are not CRLF). With allow_crlf any
CRLF passes. With strict exit 1 when a finding
is found; without it findings are printed but
exit stays 0 unless the file is missing. The
json flag emits the full report dict.

scan_text is stateless: only local variables and
a fresh findings list per call, so repeated
scans of the same text return identical results.
"""
import argparse, json, os, sys
TOOL = "crlf-lint"

def scan_text(text, filename="", allow_crlf=False, strict=False):
    findings = []
    text = text or ""
    allow_crlf = bool(allow_crlf)
    if not allow_crlf:
        lines = text.splitlines(True)
        for lineno, line in enumerate(lines, start=1):
            if line.endswith("\r\n"):
                col = len(line) - 1
                findings.append({"file": filename, "line": lineno, "column": col, "count": 1, "kind": "crlf_line_end", "allow_crlf": allow_crlf})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_crlf": allow_crlf, "finding_count": len(findings), "findings": findings, "errors": []}

scan = scan_text

def scan_file(path, allow_crlf=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_crlf": bool(allow_crlf), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), allow_crlf=allow_crlf, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline CRLF checker: report lines ending with CRLF.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-crlf", action="store_true", dest="allow_crlf", help="Allow CRLF line endings")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a CRLF line ending is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_crlf=args.allow_crlf, strict=args.strict)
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
