#!/usr/bin/env python3
"""consecutive-blank-lines-lint - offline consecutive blank lines checker.

No network, stdlib only. Reports each run of blank lines longer
than the allowed maximum (default 1, so runs of 2 or more blank
lines are reported), with file, line (first line of the run),
column 1, count (number of blank lines in the run), kind
consecutive_blank_lines, end_line and max_blank. A blank line
is empty or whitespace-only. A single blank line passes under
the default maximum. With --strict exit 1 when a finding is
found; without it findings are printed but exit stays 0 unless
the file is missing. --json emits the full report dict.
"""
import argparse, json, os, sys
TOOL = "consecutive-blank-lines-lint"
DEFAULT_MAX_BLANK = 1
KIND = "consecutive_blank_lines"

def scan_text(text, filename="", max_blank=DEFAULT_MAX_BLANK, strict=False):
    findings = []
    run_start = None
    run_count = 0
    lines = (text or "").splitlines()
    def flush():
        if run_start is not None and run_count > max_blank:
            findings.append({"file": filename, "line": run_start, "column": 1, "count": run_count, "kind": KIND, "end_line": run_start + run_count - 1, "max_blank": max_blank})
    for lineno, raw in enumerate(lines, 1):
        if raw.strip() == "":
            if run_start is None:
                run_start = lineno
                run_count = 1
            else:
                run_count += 1
        else:
            flush()
            run_start = None
            run_count = 0
    flush()
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "max_blank": max_blank, "finding_count": len(findings), "findings": findings, "errors": []}

def scan_file(path, max_blank=DEFAULT_MAX_BLANK, strict=False):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "max_blank": max_blank, "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), max_blank=max_blank, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d end_line=%d max_blank=%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"], f["end_line"], f["max_blank"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline consecutive blank lines checker: report runs of blank lines over the allowed maximum.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--max-blank", type=int, default=DEFAULT_MAX_BLANK, dest="max_blank", help="Maximum allowed consecutive blank lines (default: 1)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when consecutive blank lines are found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    if args.max_blank < 0:
        ap.error("--max-blank must be at least 0")
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, max_blank=args.max_blank, strict=args.strict)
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
