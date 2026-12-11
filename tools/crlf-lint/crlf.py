#!/usr/bin/env python3
"""crlf-lint - offline CRLF/CR line ending checker.

No network, stdlib only. Reports CRLF (carriage return
followed by line feed) and lone CR line endings with
file, 1-based line number, 1-based column of the
carriage return, count (2 for CRLF, 1 for CR) and kind
(crlf_line_ending or cr_line_ending). LF-only text
passes. Files are read without universal-newline
translation so CRLF and CR are seen as written.
With --allow-crlf CRLF endings pass; with --allow-cr
lone CR endings pass. With --strict exit 1 when a
finding is found; without it findings are printed but
exit stays 0 unless the file is missing. --json emits
the full report dict.
"""
import argparse, json, os, sys
TOOL = "crlf-lint"

def scan_text(text, filename="", allow_crlf=False, allow_cr=False, strict=False):
    findings = []
    text = text or ""
    line = 1
    col = 1
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "\r":
            if i + 1 < n and text[i + 1] == "\n":
                if not allow_crlf:
                    findings.append({"file": filename, "line": line, "column": col, "count": 2, "kind": "crlf_line_ending", "allow_crlf": bool(allow_crlf), "allow_cr": bool(allow_cr)})
                i += 2
            else:
                if not allow_cr:
                    findings.append({"file": filename, "line": line, "column": col, "count": 1, "kind": "cr_line_ending", "allow_crlf": bool(allow_crlf), "allow_cr": bool(allow_cr)})
                i += 1
            line += 1
            col = 1
        elif ch == "\n":
            i += 1
            line += 1
            col = 1
        else:
            i += 1
            col += 1
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_crlf": bool(allow_crlf), "allow_cr": bool(allow_cr), "finding_count": len(findings), "findings": findings, "errors": []}

def scan_file(path, allow_crlf=False, allow_cr=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_crlf": bool(allow_crlf), "allow_cr": bool(allow_cr), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), allow_crlf=allow_crlf, allow_cr=allow_cr, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline CRLF/CR checker: report CRLF and lone CR line endings.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-crlf", action="store_true", dest="allow_crlf", help="Allow CRLF line endings")
    ap.add_argument("--allow-cr", action="store_true", dest="allow_cr", help="Allow lone CR line endings")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a CRLF or CR line ending is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_crlf=args.allow_crlf, allow_cr=args.allow_cr, strict=args.strict)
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
