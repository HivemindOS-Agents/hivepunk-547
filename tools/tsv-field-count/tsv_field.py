#!/usr/bin/env python3
"""tsv-field-count - offline TSV field-count checker.

No network, stdlib only. Splits each line on tabs
(a trailing tab creates a final empty field), counts
fields per line, and reports total_lines,
total_fields, expected_fields (the most frequent
field count, ties broken by the smallest count;
0 for empty text), and one inconsistent_fields
finding per line whose count differs from expected,
with file, 1-based line, column 1, count 1, fields,
and expected. Scans are stateless: fresh
computation per call. A missing file exits 1.
Without strict, findings are printed but exit is 0;
with strict, findings exit 1.
"""
import argparse, json, os, sys
from collections import Counter
TOOL = "tsv-field-count"

def count_text(text, filename="", strict=False):
    text = text or ""
    lines = text.splitlines()
    field_counts = [len(line.split("\t")) for line in lines]
    total_fields = sum(field_counts)
    if field_counts:
        freq = Counter(field_counts)
        expected = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    else:
        expected = 0
    findings = []
    for lineno, n in enumerate(field_counts, start=1):
        if n != expected:
            findings.append({"file": filename, "line": lineno, "column": 1, "count": 1, "kind": "inconsistent_fields", "fields": n, "expected": expected})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "total_lines": len(lines), "total_fields": total_fields, "expected_fields": expected, "finding_count": len(findings), "findings": findings, "errors": []}

scan_text = count_text

def scan_file(path, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "total_lines": 0, "total_fields": 0, "expected_fields": 0, "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return count_text(text, filename=str(path), strict=strict)

scan = scan_file

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d lines, %d fields, %d findings)" % (status, report["file"], report["total_lines"], report["total_fields"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d (fields=%d expected=%d)" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"], f["fields"], f["expected"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline TSV field counter: report per-line field counts and lines with an inconsistent field count.")
    ap.add_argument("path", nargs="?", default="sample_data.tsv", help="TSV file to check (default: sample_data.tsv)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when an inconsistent_fields finding is found")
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
