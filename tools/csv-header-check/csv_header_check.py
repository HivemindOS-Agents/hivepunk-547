#!/usr/bin/env python3
"""Offline CSV header checker: empty, duplicate, whitespace-padded names.
Exit 0 clean, 1 issues found, 2 unreadable / no header.
"""
import argparse
import csv
import json
import sys
from pathlib import Path


def check_headers(headers):
    """Return list of issue dicts for a header row (list of strings)."""
    issues = []
    seen = {}
    for idx, name in enumerate(headers, start=1):
        if name == "":
            issues.append({"column": idx, "kind": "empty", "name": name,
                           "message": f"column {idx}: empty header name"})
            continue
        if name != name.strip():
            issues.append({"column": idx, "kind": "whitespace-padded", "name": name,
                           "message": f"column {idx}: whitespace-padded header name {name!r}"})
        if name in seen:
            issues.append({"column": idx, "kind": "duplicate", "name": name,
                           "message": f"column {idx}: duplicate header name {name!r} (first at column {seen[name]})"})
        else:
            seen[name] = idx
    return issues


def check_file(path):
    """Return (issues, error). error is non-None when unreadable (exit 2)."""
    p = Path(path)
    try:
        with p.open("r", newline="", encoding="utf-8") as fh:
            reader = csv.reader(fh)
            try:
                headers = next(reader)
            except StopIteration:
                return None, f"{path}: no header row (empty file)"
    except FileNotFoundError:
        return None, f"{path}: not found"
    except IsADirectoryError:
        return None, f"{path}: is a directory"
    except UnicodeDecodeError as exc:
        return None, f"{path}: not UTF-8 text ({exc})"
    except OSError as exc:
        return None, f"{path}: unreadable ({exc})"
    return check_headers(headers), None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check CSV headers for empty, duplicate and whitespace-padded names.")
    parser.add_argument("path", help="CSV file to check")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)
    issues, error = check_file(args.path)
    if error is not None:
        if args.json:
            print(json.dumps({"path": args.path, "error": error, "issues": []}, indent=2))
        else:
            print(error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"path": args.path, "ok": not issues, "issues": issues}, indent=2))
    else:
        for issue in issues:
            print(issue["message"])
        if not issues:
            print(f"{args.path}: headers OK")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
