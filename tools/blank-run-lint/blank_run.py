#!/usr/bin/env python3
"""blank-run-lint - offline consecutive blank lines checker.

No network, stdlib only. Reports each maximal run
of at least two consecutive blank lines (empty or
whitespace-only) once per run, at the second blank
line of the run, column 1, count 1, kind blank_run.
Single isolated blank lines, non-blank text, empty
text, and bare input with no non-blank lines pass.
With allow_blank_run such runs pass. With strict
exit 1 when a finding is found; without it findings
are printed but exit stays 0 unless file missing.
The json flag emits the full report dict.

scan_text is stateless: only local variables and a
fresh findings list per call, so repeated scans of
the same text return identical results.
"""
import argparse, json, os, sys
TOOL = "blank-run-lint"
MIN_RUN = 2

def scan_text(text, filename="", allow_blank_run=False, strict=False):
    findings = []
    text = text or ""
    allow_blank_run = bool(allow_blank_run)
    if not allow_blank_run:
        lines = text.splitlines()
        # Bare/empty input: no non-blank line at all (empty text,
        # a single blank line, or only blank/whitespace lines)
        # passes; there is no content for a blank run to separate.
        if any(line.strip() != "" for line in lines):
            run_start = None
            run_len = 0
            for lineno, line in enumerate(lines, start=1):
                if line.strip() == "":
                    if run_len == 0:
                        run_start = lineno
                    run_len += 1
                else:
                    if run_len >= MIN_RUN:
                        findings.append({"file": filename, "line": run_start + 1, "column": 1, "count": 1, "kind": "blank_run", "allow_blank_run": allow_blank_run})
                    run_start = None
                    run_len = 0
            if run_len >= MIN_RUN:
                findings.append({"file": filename, "line": run_start + 1, "column": 1, "count": 1, "kind": "blank_run", "allow_blank_run": allow_blank_run})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_blank_run": allow_blank_run, "finding_count": len(findings), "findings": findings, "errors": []}

scan = scan_text

def scan_file(path, allow_blank_run=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_blank_run": bool(allow_blank_run), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), allow_blank_run=allow_blank_run, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline blank-run checker: report runs of at least two consecutive blank lines.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-blank-run", action="store_true", dest="allow_blank_run", help="Allow runs of consecutive blank lines")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a blank_run finding is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_blank_run=args.allow_blank_run, strict=args.strict)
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
