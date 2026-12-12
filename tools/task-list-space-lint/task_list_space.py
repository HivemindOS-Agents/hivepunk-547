#!/usr/bin/env python3
"""task-list-space-lint - offline task-list-space checker.

No network, stdlib only. Reports each line starting
with -, * or + at column 1, then space/tab, then
[ ] or [x]/[X], not followed by a space, tab, or
end of line, once per line, with file, 1-based line,
column of the character after ']', count 1, and kind
task_list_no_space. Indented lines, blank lines,
bare items, non-task brackets, and properly spaced
task items pass. With allow_no_space such lines pass.
With strict exit 1 when a finding is found; without
it findings are printed but exit stays 0 unless file
missing. The json flag emits the full report dict.

scan_text is stateless: only local variables and a
fresh findings list per call, so repeated scans of
the same text return identical results.
"""
import argparse, json, os, sys
TOOL = "task-list-space-lint"

def scan_text(text, filename="", allow_no_space=False, strict=False):
    findings = []
    text = text or ""
    allow_no_space = bool(allow_no_space)
    if not allow_no_space:
        for lineno, line in enumerate(text.splitlines(), start=1):
            if not line or line[0] not in ("-", "*", "+"):
                continue
            i = 1
            if i >= len(line) or line[i] not in (" ", "\t"):
                continue
            while i < len(line) and line[i] in (" ", "\t"):
                i += 1
            if i + 2 >= len(line) or line[i] != "[" or line[i + 1] not in (" ", "x", "X") or line[i + 2] != "]":
                continue
            m = i + 3
            if m >= len(line):
                continue
            if line[m] in (" ", "\t"):
                continue
            findings.append({"file": filename, "line": lineno, "column": m + 1, "count": 1, "kind": "task_list_no_space", "allow_no_space": allow_no_space})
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
    ap = argparse.ArgumentParser(description="Offline task-list-space checker: report task list items with no space after the checkbox.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-no-space", action="store_true", dest="allow_no_space", help="Allow task list items with no space after the checkbox")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a task_list_no_space finding is found")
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
