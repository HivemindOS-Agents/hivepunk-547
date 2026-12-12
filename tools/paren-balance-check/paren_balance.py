#!/usr/bin/env python3
"""paren-balance-check - offline parenthesis balance checker.

No network, stdlib only. Checks parenthesis balance
per line independently. Parentheses inside double
quotes are ignored, and a backslash escapes the
next character. At most one unbalanced_paren
finding per line: the first unmatched closing
parenthesis (column of that ')'), or if none, an
unclosed opening parenthesis (column of the
 earliest unmatched '('). Reports total_lines,
finding_count, findings (file, line, column,
count 1, kind, message) and errors. Scans are
stateless. A missing file exits 1. Without
strict, findings are printed but exit is 0; with
strict, findings exit 1.
"""
import argparse, json, os, sys
TOOL = "paren-balance-check"

def count_text(text, filename="", strict=False):
    text = text or ""
    lines = text.splitlines()
    findings = []
    for lineno, line in enumerate(lines, start=1):
        stack = []  # columns of unmatched '('
        bad_close = None
        in_quote = False
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_quote = not in_quote
            elif not in_quote and ch == "(":
                stack.append(i + 1)
            elif not in_quote and ch == ")":
                if stack:
                    stack.pop()
                elif bad_close is None:
                    bad_close = i + 1
                    break
            i += 1
        if bad_close is not None:
            findings.append({"file": filename, "line": lineno, "column": bad_close, "count": 1, "kind": "unbalanced_paren", "message": "unmatched closing parenthesis"})
        elif stack:
            findings.append({"file": filename, "line": lineno, "column": stack[0], "count": 1, "kind": "unbalanced_paren", "message": "unclosed opening parenthesis"})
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
    ap = argparse.ArgumentParser(description="Offline parenthesis balance checker: report lines with unmatched or unclosed parentheses.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when an unbalanced_paren finding is found")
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
