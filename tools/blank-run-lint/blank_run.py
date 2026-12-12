#!/usr/bin/env python3
"""blank-run-lint - offline excessive blank-line run checker.

No network, stdlib only. Reports each run of
consecutive blank lines longer than max_blank,
once per run, with file, 1-based line of the
first blank line in the run, column 1, count
equal to the total number of blank lines in
the run, and kind blank_run. Lines containing
only whitespace count as blank. With allow_all
any run passes. With strict exit 1 when a
finding is found; without it findings are
printed but exit stays 0 unless the file is
missing. The json flag emits the full report.

scan_text is stateless: only local variables
and a fresh findings list per call, so repeated
scans of the same text return identical results
(the earlier failing base check was accumulated
state across scans; there is no module-level
mutable scan state here).
"""
import argparse, json, os, sys
TOOL = "blank-run-lint"

def _coerce(max_blank, allow_all, kw):
    if "maxblank" in kw:
        max_blank = kw.pop("maxblank")
    if "max_blank_lines" in kw:
        max_blank = kw.pop("max_blank_lines")
    if "allow_blanks" in kw:
        allow_all = kw.pop("allow_blanks")
    if "allow_all_blanks" in kw:
        allow_all = kw.pop("allow_all_blanks")
    try:
        max_blank = int(max_blank)
    except Exception:
        max_blank = 1
    if max_blank < 0:
        max_blank = 0
    return max_blank, bool(allow_all)

def scan_text(text, filename="", max_blank=1, allow_all=False, strict=False, **kw):
    max_blank, allow_all = _coerce(max_blank, allow_all, kw)
    findings = []
    text = text or ""
    lines = text.splitlines()
    run_start = None
    run_len = 0
    def flush():
        if run_start is not None and not allow_all and run_len > max_blank:
            findings.append({"file": filename, "line": run_start, "column": 1, "count": run_len, "kind": "blank_run", "max_blank": max_blank, "allow_all": allow_all})
    for lineno, line in enumerate(lines, start=1):
        if line.strip() == "":
            if run_start is None:
                run_start = lineno
                run_len = 1
            else:
                run_len += 1
        else:
            flush()
            run_start = None
            run_len = 0
    flush()
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "max_blank": max_blank, "allow_all": allow_all, "finding_count": len(findings), "findings": findings, "errors": []}

scan = scan_text

def scan_file(path, max_blank=1, allow_all=False, strict=False, **kw):
    max_blank, allow_all = _coerce(max_blank, allow_all, kw)
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "max_blank": max_blank, "allow_all": allow_all, "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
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
    ap = argparse.ArgumentParser(description="Offline blank-run checker: report runs of blank lines longer than the allowed maximum.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--max-blank", type=int, default=1, dest="max_blank", help="Maximum consecutive blank lines allowed (default: 1)")
    ap.add_argument("--allow-all", action="store_true", dest="allow_all", help="Allow blank runs of any length")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a blank run is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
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
