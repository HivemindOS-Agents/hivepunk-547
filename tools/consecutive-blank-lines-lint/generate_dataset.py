#!/usr/bin/env python3
"""Generate publishable CSV/JSONL dataset rows from lint findings.

Each row represents one finding from consecutive_blank_lint.py:
the 2nd and later lines of each run of consecutive blank lines
(whitespace-only lines), with the MD012-style exemption for blank
lines inside fenced code blocks.

Columns, in order: file, line, column, rule
  file   path exactly as given on the command line
  line   1-based line number of the extra blank line
  column 1-based column (always 1 for this rule)
  rule   finding kind (consecutive_blank_line)

Output is deterministic: input files are processed in the order
given, findings within a file are in increasing line order, CSV
uses a fixed header and LF line endings, and JSONL objects use a
fixed key order (file, line, column, rule).

No network use. Reuses consecutive_blank_lint.scan_file so the
generator and the linter can never disagree on a finding.
"""
import argparse
import csv
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import consecutive_blank_lint as lint

RULE = "consecutive_blank_line"
FIELDS = ["file", "line", "column", "rule"]


def _resolve(path):
    if os.path.exists(path):
        return path
    candidate = os.path.join(HERE, path)
    return candidate if os.path.exists(candidate) else path


def collect_rows(paths):
    """Return (rows, errors): one dict per finding, in input order."""
    rows = []
    errors = []
    for path in paths:
        report = lint.scan_file(_resolve(str(path)))
        if report.get("errors"):
            for err in report["errors"]:
                errors.append(err)
            continue
        for finding in report["findings"]:
            rows.append({
                "file": str(path),
                "line": int(finding["line"]),
                "column": int(finding["column"]),
                "rule": finding.get("kind", RULE),
            })
    return rows, errors


def rows_to_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


def rows_to_jsonl(rows):
    return "".join(json.dumps(row, separators=(", ", ": ")) + "\n" for row in rows)


def render(rows, fmt="csv"):
    if fmt == "jsonl":
        return rows_to_jsonl(rows)
    if fmt == "csv":
        return rows_to_csv(rows)
    raise ValueError("unknown format: %r (expected csv or jsonl)" % fmt)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Emit CSV/JSONL dataset rows (file,line,column,rule) from lint findings.")
    ap.add_argument("paths", nargs="*", default=["sample_data.md"], help="Markdown/text file(s) to scan (default: sample_data.md)")
    ap.add_argument("--format", choices=["csv", "jsonl"], default="csv", help="Output format (default: csv)")
    ap.add_argument("-o", "--output", default=None, help="Write to this file instead of stdout")
    args = ap.parse_args(argv)
    paths = args.paths or ["sample_data.md"]
    rows, errors = collect_rows(paths)
    if errors:
        for err in errors:
            print("ERROR: %s: %s" % (err.get("file", "?"), err.get("message", err)), file=sys.stderr)
        return 2
    text = render(rows, args.format)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
