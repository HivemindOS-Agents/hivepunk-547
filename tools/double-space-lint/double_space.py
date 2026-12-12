#!/usr/bin/env python3
"""double-space-lint - offline double-space checker.

No network, stdlib only. Reports each non-blank line
that has two or more consecutive spaces after its
leading indentation, once per line, with file,
1-based line, column of the first such space,
count 1, and kind double_space. Blank lines are
ignored, as is leading indentation. With
allow_double any such spacing passes. With strict
exit 1 when a finding is found; without it findings
are printed but exit stays 0 unless the file is
missing. The json flag emits the full report dict.

scan_text is stateless: only local variables and a
fresh findings list per call, so repeated scans of
the same text return identical results.
"""
import argparse, json, os, sys
TOOL = "double-space-lint"

def scan_text(text, filename="", allow_double=False, strict=False):
    findings = []
    text = text or ""
    allow_double = bool(allow_double)
    if not allow_double:
        for lineno, line in enumerate(text.splitlines(), start=1):
            if line.strip() == "":
                continue
            stripped = line.lstrip(" \t")
            offset = len(line) - len(stripped)
            idx = stripped.find("  ")
            if idx >= 0:
                findings.append({"file": filename, "line": lineno, "column": offset + idx + 1, "count": 1, "kind": "double_space", "allow_double": allow_double})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_double": allow_double, "finding_count": len(findings), "findings": findings, "errors": []}

scan = scan_text

def scan_file(path, allow_double=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_double": bool(allow_double), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), allow_double=allow_double, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline double-space checker: report two or more consecutive spaces after leading indentation.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-double", action="store_true", dest="allow_double", help="Allow double spaces")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a double space is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_double=args.allow_double, strict=args.strict)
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
