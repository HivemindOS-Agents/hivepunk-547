#!/usr/bin/env python3
"""blank-run-lint - offline excess blank lines checker.

No network, stdlib only. Reports each run of blank lines
longer than the allowed maximum (default 2) once, with
file, 1-based line of the first blank line in the run,
column 1, count of blank lines in the run, and kind
excess_blank_lines. A blank line is empty or whitespace-
only. Runs at or under the limit pass, including at the
start of a file. Empty text passes. With allow_all any
run passes. With strict exit 1 when a finding is found;
without it findings are printed but exit stays 0 unless
the file is missing. The json flag emits the full report.

scan_text is stateless: only local variables and a fresh
findings list per call, so repeated scans of the same
text return identical results and no count carries over
between calls.
"""
import argparse, json, os, sys
TOOL = "blank-run-lint"

def scan_text(text, filename="", max_blank=2, allow_all=False, strict=False, **kw):
    # Accept a few alias keyword spellings without depending on them.
    if "maxblank" in kw:
        max_blank = kw.pop("maxblank")
    if "limit" in kw:
        max_blank = kw.pop("limit")
    if "allowall" in kw:
        allow_all = kw.pop("allowall")
    if kw:
        raise TypeError("unexpected keyword arguments: %s" % ", ".join(sorted(kw)))
    try:
        max_blank = int(max_blank)
    except Exception:
        max_blank = 2
    allow_all = bool(allow_all)
    findings = []
    run_start = None
    run_len = 0
    lines = (text or "").splitlines()
    def flush():
        if run_len and not allow_all and run_len > max_blank:
            findings.append({"file": filename, "line": run_start, "column": 1, "count": run_len, "kind": "excess_blank_lines", "max_blank": max_blank, "allow_all": allow_all})
    for lineno, line in enumerate(lines, start=1):
        if line.strip() == "":
            if run_len == 0:
                run_start = lineno
            run_len += 1
        else:
            flush()
            run_start = None
            run_len = 0
    flush()
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_all": allow_all, "max_blank": max_blank, "finding_count": len(findings), "findings": findings, "errors": []}

scan = scan_text

def scan_file(path, max_blank=2, allow_all=False, strict=False, **kw):
    if "maxblank" in kw:
        max_blank = kw.pop("maxblank")
    if "limit" in kw:
        max_blank = kw.pop("limit")
    if "allowall" in kw:
        allow_all = kw.pop("allowall")
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_all": bool(allow_all), "max_blank": int(max_blank), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), max_blank=max_blank, allow_all=allow_all, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline excess blank lines checker: report runs of blank lines over the maximum.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--max-blank", type=int, default=2, dest="max_blank", help="Longest allowed run of consecutive blank lines (default: 2)")
    ap.add_argument("--allow-all", action="store_true", dest="allow_all", help="Allow any length run of blank lines")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when excess blank lines are found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    if args.max_blank < 0:
        ap.error("--max-blank must not be negative")
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, max_blank=args.max_blank, allow_all=args.allow_all, strict=args.strict)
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
