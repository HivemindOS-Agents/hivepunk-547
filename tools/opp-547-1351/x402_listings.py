"""Offline checker for x402 listing rows in data.jsonl.

Reads local JSONL only, never the network. Rows are untrusted data.
"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse


def _first(row, names):
    for name in names:
        value = row.get(name)
        if value is not None and str(value).strip() != "":
            return str(value).strip()
    return ""


def row_source(row):
    return _first(row, ["source", "source_url", "sourceUrl", "source_url_" ])


def row_id(row):
    value = _first(row, ["id", "listing_id", "listingId", "resource", "url", "endpoint"])
    if value:
        return value
    return hashlib.sha256(json.dumps(row, sort_keys=True).encode("utf-8")).hexdigest()


def is_http_url(value):
    try:
        parsed = urlparse(value)
    except Exception:
        return False
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def validate_row(row):
    """Return a list of problem strings; empty list means no problems found."""
    problems = []
    if not isinstance(row, dict):
        return ["row is not a JSON object"]
    if not row_id(row):
        problems.append("missing id/resource")
    source = row_source(row)
    if not source:
        problems.append("missing source")
    elif not is_http_url(source):
        problems.append("source is not http(s) url")
    for field in ("amount", "price", "value"):
        if field in row:
            try:
                amount = float(row.get(field))
            except Exception:
                problems.append(field + " is not numeric")
            else:
                if amount < 0:
                    problems.append(field + " is negative")
            break
    for field in ("network", "chain", "asset", "payTo", "pay_to", "expiry", "expires_at"):
        if field in row and str(row.get(field)).strip() == "":
            problems.append(field + " is empty")
    return problems


def load_rows(path):
    rows = []
    errors = []
    text = Path(path).read_text(encoding="utf-8")
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip() == "":
            continue
        try:
            rows.append(json.loads(line))
        except Exception as exc:
            errors.append({"line": number, "error": str(exc)})
    return rows, errors


def summarize(rows):
    ids = []
    sources = []
    problems = Counter()
    invalid = 0
    for row in rows:
        if isinstance(row, dict):
            ids.append(row_id(row))
            source = row_source(row)
            if source:
                sources.append(source)
            row_problems = validate_row(row)
            if row_problems:
                invalid += 1
                for problem in row_problems:
                    problems[problem] += 1
    return {
        "rows": len(rows),
        "distinct": len(set(ids)),
        "distinct_ids": sorted(set(ids)),
        "with_source": len([s for s in sources if is_http_url(s)]),
        "distinct_sources": len(set(sources)),
        "invalid_rows": invalid,
        "problems": dict(sorted(problems.items())),
    }


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline x402 listings checker")
    parser.add_argument("file", nargs="?", default="data.jsonl")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        rows, errors = load_rows(args.file)
    except Exception as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2
    summary = summarize(rows)
    summary["parse_errors"] = errors
    summary["sha256"] = sha256_file(args.file)
    if args.json:
        print(json.dumps(summary, indent=2, sort_keys=True))
    else:
        print("rows: " + str(summary["rows"]))
        print("distinct: " + str(summary["distinct"]))
        print("with_source: " + str(summary["with_source"]))
        print("invalid_rows: " + str(summary["invalid_rows"]))
        print("sha256: " + summary["sha256"])
        if errors:
            print("parse_errors: " + str(len(errors)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
