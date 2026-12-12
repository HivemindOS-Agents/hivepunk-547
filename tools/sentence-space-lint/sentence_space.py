#!/usr/bin/env python3
"""sentence-space-lint - offline sentence spacing linter.

No network, stdlib only. Finds a sentence terminator
(. ! ?) immediately followed by a capital letter.
Well-formed spacing is exactly one space. Any other
spacing (none, a tab, or two or more spaces) yields
one sentence_space finding per occurrence, with file,
1-based line, 1-based column of the terminator,
count 1, kind, found, and message. Terminators at
end of line, or followed by lowercase/digit/end, are
ignored. Scans are stateless. Missing file exits 1.
Without strict, findings print but exit 0; with
strict, findings exit 1.
"""
import argparse, json, os, re, sys
TOOL = "sentence-space-lint"
PATTERN = re.compile(r"([.!?])([ \t]*)(?=[A-Z])")

def count_text(text, filename="", strict=False):
    text = text or ""
    findings = []
    lines = text.splitlines()
    for lineno, line in enumerate(lines, start=1):
        for m in PATTERN.finditer(line):
            found = m.group(2)
            if found == " ":
                continue
            findings.append({"file": filename, "line": lineno, "column": m.start(1) + 1, "count": 1, "kind": "sentence_space", "found": found, "message": "expected exactly one space after sentence terminator, found %r" % found})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "total_lines": len(lines), "finding_count": len(findings), "findings": findings, "errors": []}

scan_text = count_text

def scan_file(path, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "total_lines": 0, "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return count_text(text, filename=str(path), strict=strict)

scan = scan_file

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d lines, %d findings)" % (status, report["file"], report["total_lines"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d (%s)" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"], f["message"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline sentence spacing linter: report non-single spacing after sentence terminators.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a sentence_space finding is found")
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
