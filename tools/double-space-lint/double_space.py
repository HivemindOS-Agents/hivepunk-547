#!/usr/bin/env python3
"""double-space-lint - offline double-space checker.

No network, stdlib only. Reports each line containing
two or more consecutive ASCII space characters, once
per line, with file, 1-based line, column of the
second space of the first occurrence, count 1, and
kind double_space. Single spaces and tabs pass.
With allow_double_spaces such lines pass. With strict
exit 1 when a finding is found; without it findings
are printed but exit stays 0 unless file missing.
The json flag emits the full report dict.

scan_text is stateless: only local variables and a
fresh findings list per call, so repeated scans of
the same text return identical results.
"""
import argparse, json, os, sys
TOOL = "double-space-lint"

def scan_text(text, filename="", allow_double_spaces=False, strict=False):
    findings = []
    text = text or ""
    allow_double_spaces = bool(allow_double_spaces)
    if not allow_double_spaces:
        for lineno, line in enumerate(text.splitlines(), start=1):
            idx = line.find("  ")
            if idx >= 0:
                findings.append({"file": filename, "line": lineno, "column": idx + 2, "count": 1, "kind": "double_space", "allow_double_spaces": allow_double_spaces})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_double_spaces": allow_double_spaces, "finding_count": len(findings), "findings": findings, "errors": []}

scan = scan_text

def scan_file(path, allow_double_spaces=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_double_spaces": bool(allow_double_spaces), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), allow_double_spaces=allow_double_spaces, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline double-space checker: report lines with two consecutive spaces.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-double-spaces", action="store_true", dest="allow_double_spaces", help="Allow lines with double spaces")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a double_space finding is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_double_spaces=args.allow_double_spaces, strict=args.strict)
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
