#!/usr/bin/env python3
"""punct-space-lint - offline space-before-punctuation checker.

No network, stdlib only. Reports each non-blank line
that has whitespace immediately before punctuation
(one of , . ! ? ; :) once per line, with file,
1-based line, column of the first such whitespace,
count 1, and kind space_before_punct. Blank lines
are ignored. With allow_space any such spacing
passes. With strict exit 1 when a finding is found;
without it findings are printed but exit stays 0
unless the file is missing. The json flag emits the
full report dict.

scan_text is stateless: only local variables and a
fresh findings list per call, so repeated scans of
the same text return identical results.
"""
import argparse, json, os, re, sys
TOOL = "punct-space-lint"
PATTERN = re.compile(r"[ \t]+(?=[,.!?;:])")

def scan_text(text, filename="", allow_space=False, strict=False):
    findings = []
    text = text or ""
    allow_space = bool(allow_space)
    if not allow_space:
        for lineno, line in enumerate(text.splitlines(), start=1):
            if line.strip() == "":
                continue
            m = PATTERN.search(line)
            if m:
                findings.append({"file": filename, "line": lineno, "column": m.start() + 1, "count": 1, "kind": "space_before_punct", "allow_space": allow_space})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_space": allow_space, "finding_count": len(findings), "findings": findings, "errors": []}

scan = scan_text

def scan_file(path, allow_space=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_space": bool(allow_space), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), allow_space=allow_space, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline space-before-punctuation checker: report whitespace before punctuation.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-space", action="store_true", dest="allow_space", help="Allow whitespace before punctuation")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when space before punctuation is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_space=args.allow_space, strict=args.strict)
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
