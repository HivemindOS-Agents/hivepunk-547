#!/usr/bin/env python3
"""checkbox-space-lint - offline task-list checkbox space checker.

No network, stdlib only. Reports each line starting
at column 1 with '- ' or '* ' followed by '[',
one of space/x/X, ']', whose following character
is not a space, tab, or end of line, once per line,
with file, 1-based line, column of that character,
count 1, and kind checkbox_no_space. Indented lines,
blank lines, bare checkboxes, non-checkbox lines and
properly spaced lines pass. With allow_no_space such
lines pass. With strict exit 1 when a finding is
found; without it findings are printed but exit
stays 0 unless file missing. The json flag emits
the full report dict.

scan_text is stateless: only local variables and a
fresh findings list per call, so repeated scans of
the same text return identical results.
"""
import argparse, json, os, sys
TOOL = "checkbox-space-lint"

def _checkbox_end(line):
    """Return index after ']' for a column-1 checkbox, or None."""
    if len(line) < 4:
        return None
    if line[0] not in "-*" or line[1] != " ":
        return None
    if line[2] != "[" or line[3] not in " xX":
        return None
    if len(line) < 5 or line[4] != "]":
        return None
    return 5

def scan_text(text, filename="", allow_no_space=False, strict=False):
    findings = []
    text = text or ""
    allow_no_space = bool(allow_no_space)
    if not allow_no_space:
        for lineno, line in enumerate(text.splitlines(), start=1):
            end = _checkbox_end(line)
            if end is None:
                continue
            rest = line[end:]
            if rest.endswith("\r"):
                rest = rest[:-1]
            if rest == "":
                continue
            if rest[0] in (" ", "\t"):
                continue
            findings.append({"file": filename, "line": lineno, "column": end + 1, "count": 1, "kind": "checkbox_no_space", "allow_no_space": allow_no_space})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_no_space": allow_no_space, "finding_count": len(findings), "findings": findings, "errors": []}

scan = scan_text

def scan_file(path, allow_no_space=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_no_space": bool(allow_no_space), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), allow_no_space=allow_no_space, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline checkbox space checker: report task-list checkboxes with no space after the bracket.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-no-space", action="store_true", dest="allow_no_space", help="Allow checkboxes with no space after the bracket")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a checkbox_no_space finding is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_no_space=args.allow_no_space, strict=args.strict)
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
