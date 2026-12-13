#!/usr/bin/env python3
"""repair-log-rows - offline JSONL repair-log to dataset-row converter.

No network, stdlib only. Reads a JSONL file of repair records (one JSON
object per line) and emits one dataset row per record with exactly the
fields: folder, check, attempts, status, last_seen.

A line that is not valid JSON, is not a JSON object, or is missing both
folder and check becomes an error entry (type bad_json / not_an_object /
missing_fields), is counted in line_count and error_count, and is skipped,
so remaining good lines still become rows. Duplicate (folder, check) pairs
are kept in file order, each row carries row_index and the later one is
flagged duplicate. Missing fields default: folder "", check "", attempts 0,
status "unknown", last_seen None. A missing input file exits 1 with a
file_not_found error. With --strict, any bad line or duplicate exits 1.
Scans are stateless: scan_text/scan_file build a fresh report each call.

scan_text(text_or_lines, source="", strict=False) returns the report dict
(tool, source, strict, line_count, row_count, error_count, rows, errors);
parse_lines is the internal tuple builder (rows, errors, line_count).
"""
import argparse, json, os, sys

TOOL = "repair-log-rows"
ROW_FIELDS = ("folder", "check", "attempts", "status", "last_seen")

def _row(record, row_index):
    raw_attempts = record.get("attempts", 0)
    if isinstance(raw_attempts, bool):
        attempts = int(raw_attempts)
    elif isinstance(raw_attempts, (int, float)):
        attempts = raw_attempts
    elif isinstance(raw_attempts, str) and raw_attempts.strip().lstrip("-").isdigit():
        attempts = int(raw_attempts.strip())
    else:
        attempts = raw_attempts
    return {
        "folder": record.get("folder", ""),
        "check": record.get("check", ""),
        "attempts": attempts,
        "status": record.get("status", "unknown"),
        "last_seen": record.get("last_seen", None),
        "row_index": row_index,
        "duplicate": False,
    }

def _cross_link(rows):
    seen = {}
    for r in rows:
        key = (r["folder"], r["check"])
        if key in seen:
            r["duplicate"] = True
        else:
            seen[key] = r
    return rows

def parse_lines(lines, source=""):
    """Internal builder: returns (rows, errors, line_count)."""
    rows, errors, line_count = [], [], 0
    for lineno, raw in enumerate(lines, start=1):
        line_count += 1
        text = raw.strip()
        if not text:
            continue
        try:
            record = json.loads(text)
        except (ValueError, TypeError) as ex:
            errors.append({"line": lineno, "type": "bad_json", "message": "not valid JSON: %s" % ex})
            continue
        if not isinstance(record, dict):
            errors.append({"line": lineno, "type": "not_an_object", "message": "JSON value is not an object"})
            continue
        if not record.get("folder") and not record.get("check"):
            errors.append({"line": lineno, "type": "missing_fields", "message": "record needs a folder or a check"})
            continue
        rows.append(_row(record, len(rows)))
    _cross_link(rows)
    return rows, errors, line_count

def _report(lines, source="", strict=False):
    rows, errors, line_count = parse_lines(lines, source)
    return {"tool": TOOL, "source": source, "strict": bool(strict),
            "line_count": line_count, "row_count": len(rows),
            "error_count": len(errors), "rows": rows, "errors": errors}

def scan_text(text_or_lines, source="", strict=False):
    """Stateless scan of a string or an iterable of lines; returns the report dict."""
    if isinstance(text_or_lines, str):
        lines = text_or_lines.splitlines()
    else:
        lines = list(text_or_lines)
    return _report(lines, source=source, strict=strict)

count_text = scan_text

def scan_file(path, strict=False):
    path = str(path)
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "source": path, "strict": bool(strict), "line_count": 0,
                "row_count": 0, "error_count": 1, "rows": [],
                "errors": [{"line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, source=path, strict=strict)

scan = scan_file

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("DUPLICATES" if any(r["duplicate"] for r in report["rows"]) else "OK")
    lines = ["%s: %s (%d lines, %d rows, %d errors)" % (status, report["source"], report["line_count"], report["row_count"], report["error_count"])]
    for r in report["rows"]:
        flag = " duplicate" if r["duplicate"] else ""
        lines.append("%d: %s | %s | attempts=%s | %s | last_seen=%s%s" % (r["row_index"], r["folder"], r["check"], r["attempts"], r["status"], r["last_seen"], flag))
    for e in report["errors"]:
        lines.append("ERROR: line %d: %s: %s" % (e["line"], e["type"], e["message"]))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Convert a JSONL repair log into one dataset row per record (folder, check, attempts, status, last_seen).")
    ap.add_argument("path", nargs="?", default="sample_data.jsonl", help="JSONL file to read (default: sample_data.jsonl)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when any line is bad or a (folder, check) pair is duplicated")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Print the whole report as JSON")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, strict=args.strict)
    report["source"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if any(e["type"] == "file_not_found" for e in report["errors"]):
        return 1
    if args.strict and (report["errors"] or any(r["duplicate"] for r in report["rows"])):
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
