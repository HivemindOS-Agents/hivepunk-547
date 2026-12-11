#!/usr/bin/env python3
"""trailing-whitespace-lint - offline trailing whitespace checker.

No network, stdlib only. Reports each line whose end (before
the line break) is spaces or tabs, with file, line, 1-based
column of the first trailing whitespace character, count of
trailing whitespace characters, and kind trailing_whitespace.
A whitespace-only line counts as trailing whitespace from
column 1. Empty lines pass. With --strict exit 1 when a
finding is found; without it findings are printed but exit
stays 0 unless the file is missing. --json emits the full
report dict.
"""
import argparse, json, os, sys
TOOL = "trailing-whitespace-lint"

def scan_text(text, filename="", strict=False):
    findings = []
    for lineno, raw in enumerate((text or "").splitlines(), 1):
        stripped = raw.rstrip(" \t")
        count = len(raw) - len(stripped)
        if count == 0:
            continue
        findings.append({"file": filename, "line": lineno, "column": len(stripped) + 1, "count": count, "kind": "trailing_whitespace", "text": raw})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "finding_count": len(findings), "findings": findings, "errors": []}

def scan_file(path, strict=False):
    try:
        with open(path, encoding="utf-8") as fh:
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
    ap = argparse.ArgumentParser(description="Offline trailing whitespace checker: report lines ending in spaces or tabs.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when trailing whitespace is found")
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
