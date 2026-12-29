import argparse
import csv
import io
import json
import sys
from pathlib import Path


def scan_text(text):
    lines = text.splitlines()
    header_line = None
    header_text = None
    for idx, line in enumerate(lines, 1):
        if line.strip() != "":
            header_line = idx
            header_text = line
            break
    if header_line is None:
        return [], 0
    rows = list(csv.reader(io.StringIO(header_text)))
    headers = rows[0] if rows else []
    seen = {}
    findings = []
    count = 0
    for col_idx, raw in enumerate(headers, 1):
        name = raw.strip()
        if name == "":
            continue
        count += 1
        key = name.casefold()
        if key in seen:
            findings.append({
                "line": header_line,
                "column": col_idx,
                "kind": "duplicate_header",
                "header": name,
                "first_seen_column": seen[key],
            })
        else:
            seen[key] = col_idx
    return findings, count


def scan_file(path):
    text = Path(path).read_text(encoding="utf-8")
    findings, count = scan_text(text)
    return findings, count


def format_text(path, findings, count):
    if not findings:
        return "OK: 0 duplicate headers (" + str(count) + " headers checked)"
    out = []
    for f in findings:
        out.append(
            "line:" + str(f["line"]) + " duplicate_header: '" + f["header"] + "' at column " + str(f["column"]) + " (first seen at column " + str(f["first_seen_column"]) + ")"
        )
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a CSV file for duplicate header names.")
    parser.add_argument("file", help="CSV file to check")
    parser.add_argument("--json", action="store_true", help="print JSON output")
    args = parser.parse_args(argv)
    findings, count = scan_file(args.file)
    if args.json:
        payload = {"file": args.file, "ok": not findings, "count": count, "duplicates": len(findings), "findings": findings}
        print(json.dumps(payload, indent=2))
    else:
        print(format_text(args.file, findings, count))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
