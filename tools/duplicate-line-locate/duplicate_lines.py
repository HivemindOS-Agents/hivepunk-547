#!/usr/bin/env python3
"""duplicate-line-lint - offline duplicate line checker.

No network, stdlib only. Reports each non-empty line whose
stripped content has already appeared earlier in the file,
with file, line, first_line and text. Whitespace-only lines
are ignored. With --strict exit 1 when duplicates are found;
without it findings are printed but exit stays 0 unless the
file is missing. --json emits the full report dict.
"""
import argparse, json, os, sys
TOOL = "duplicate-line-lint"
def scan_text(text, filename="", strict=False):
    findings = []
    seen = {}
    for lineno, raw in enumerate((text or "").splitlines(), 1):
        stripped = raw.strip()
        if not stripped:
            continue
        if stripped in seen:
            findings.append({"file": filename, "line": lineno, "first_line": seen[stripped], "text": raw})
        else:
            seen[stripped] = lineno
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
    lines = ["%s: %s (%d duplicates)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d duplicate of line %d %s" % (f.get("file") or report["file"], f["line"], f["first_line"], f["text"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)
def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline duplicate line checker: report repeated non-empty lines.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when duplicate lines are found")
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
