#!/usr/bin/env python3
"""csv-required-columns - offline CSV required-column checker.

No network, stdlib only. Verifies that required columns are
present and unique, reports missing and duplicate columns,
empty rows, and ragged rows (row width differs from header).
Exit 0 when valid, else 1.
"""
import argparse, csv, io, json, os, sys
from collections import Counter
TOOL = "csv-required-columns"

def normalize_required(required):
    out = []
    for item in required or []:
        for part in str(item).split(","):
            part = part.strip()
            if part:
                out.append(part)
    return out

def check_text(text, required=(), filename=""):
    required = normalize_required(list(required))
    errors = []
    ragged_rows = []
    empty_rows = []
    columns = []
    row_count = 0
    if text is None or text == "":
        missing = list(required)
        report = {"tool": TOOL, "file": filename, "valid": False, "required": required,
                  "columns": [], "missing_columns": missing, "duplicate_columns": [],
                  "empty_rows": [], "ragged_rows": [], "row_count": 0,
                  "errors": ["empty file: no header row"] + (["missing columns: " + ", ".join(missing)] if missing else [])}
        return report
    reader = csv.reader(io.StringIO(text))
    rows = []
    for row in reader:
        rows.append((reader.line_num, row))
    if not rows:
        header_line, header = 1, []
        data = []
    else:
        header_line, header_raw = rows[0]
        header = [c.strip() for c in header_raw]
        columns = header
        data = rows[1:]
    counts = Counter(columns)
    duplicates = sorted([name for name, n in counts.items() if n > 1])
    missing = [c for c in required if c not in counts]
    # duplicate required entries themselves
    req_counts = Counter(required)
    dup_required = sorted([c for c, n in req_counts.items() if n > 1])
    for name in dup_required:
        if name not in duplicates:
            duplicates = sorted(duplicates + [name])
    row_count = len(data)
    width = len(header)
    for lineno, row in data:
        if not row or all(c.strip() == "" for c in row):
            empty_rows.append(lineno)
        elif len(row) != width:
            ragged_rows.append({"line": lineno, "expected": width, "got": len(row)})
    if not columns:
        errors.append("empty header row")
    if missing:
        errors.append("missing columns: " + ", ".join(missing))
    if duplicates:
        errors.append("duplicate columns: " + ", ".join(duplicates))
    if empty_rows:
        errors.append("empty rows: " + ", ".join(str(x) for x in empty_rows))
    if ragged_rows:
        errors.append("ragged rows: " + ", ".join("line %d has %d fields, expected %d" % (r["line"], r["got"], r["expected"]) for r in ragged_rows))
    return {"tool": TOOL, "file": filename, "valid": not errors, "required": required,
            "columns": columns, "missing_columns": missing, "duplicate_columns": duplicates,
            "empty_rows": empty_rows, "ragged_rows": ragged_rows, "row_count": row_count,
            "errors": errors}

def check_file(path, required=()):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
    except FileNotFoundError:
        req = normalize_required(list(required))
        return {"tool": TOOL, "file": str(path), "valid": False, "required": req,
                "columns": [], "missing_columns": list(req), "duplicate_columns": [],
                "empty_rows": [], "ragged_rows": [], "row_count": 0,
                "errors": ["file not found: %s" % path]}
    return check_text(text, required, filename=str(path))

def format_report(report):
    lines = []
    if report["valid"]:
        lines.append("OK: %s (%d data rows, columns: %s)" % (report["file"], report["row_count"], ", ".join(report["columns"])))
    else:
        lines.append("INVALID: %s" % report["file"])
        for e in report["errors"]:
            lines.append("ERROR: " + e)
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline CSV checker: required columns present and unique, no empty or ragged rows.")
    ap.add_argument("path", nargs="?", default="sample_data.csv", help="CSV file to check (default: sample_data.csv)")
    ap.add_argument("--require", action="append", default=[], metavar="COL", help="Required column; repeat or use commas")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    display = args.path
    report = check_file(path, args.require)
    report["file"] = display
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    sys.exit(main())
