#!/usr/bin/env python3
"""line-stats-count - offline text line statistics.

No network, stdlib only. Counts total lines,
blank lines (empty or whitespace only), non-blank
lines, total characters excluding line breaks,
longest line length, and average line length.
Empty text gives all zeros. A missing file
exits 1 with an errors entry. Scans are
stateless: fresh computation per call.
Line splitting follows str.splitlines(): a
trailing newline does not create an extra line.
"""
import argparse, json, os, sys
TOOL = "line-stats-count"

def count_text(text, filename=""):
    text = text or ""
    lines = text.splitlines()
    total_lines = len(lines)
    blank_lines = sum(1 for line in lines if line.strip() == "")
    nonblank_lines = total_lines - blank_lines
    total_chars = sum(len(line) for line in lines)
    longest_line_length = max((len(line) for line in lines), default=0)
    average_line_length = round(total_chars / total_lines, 2) if total_lines else 0.0
    return {"tool": TOOL, "file": filename, "total_lines": total_lines, "blank_lines": blank_lines, "nonblank_lines": nonblank_lines, "total_chars": total_chars, "longest_line_length": longest_line_length, "average_line_length": average_line_length, "errors": []}

scan_text = count_text

def scan_file(path):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "total_lines": 0, "blank_lines": 0, "nonblank_lines": 0, "total_chars": 0, "longest_line_length": 0, "average_line_length": 0.0, "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return count_text(text, filename=str(path))

scan = scan_file

def format_report(report):
    status = "PROBLEMS" if report["errors"] else "OK"
    lines = ["%s: %s (%d lines, %d blank, %d non-blank)" % (status, report["file"], report["total_lines"], report["blank_lines"], report["nonblank_lines"]),
             "chars: %d" % report["total_chars"],
             "longest_line_length: %d" % report["longest_line_length"],
             "average_line_length: %s" % report["average_line_length"]]
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline line statistics counter: report total, blank and non-blank lines plus character lengths.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to analyse (default: sample_data.txt)")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path)
    report["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    return 1 if report["errors"] else 0

if __name__ == "__main__":
    sys.exit(main())
