#!/usr/bin/env python3
"""duplicate-line-locate - offline duplicate-line search over local text.

No network, stdlib only. Reports every occurrence of a non-blank
stripped line that occurs more than once within the same file,
one row per occurrence. Leading/trailing whitespace is stripped
before comparing; internal spacing and case are preserved.
Blank lines never match. Each row is {file, line, column, text,
count} with column 1 and count the occurrences in that file,
sorted by (file, line, column). See README.md.
"""
import argparse, csv, io, json, os, sys
from collections import Counter
TOOL = "duplicate-line-locate"
TEXT_SUFFIXES = (".md", ".txt")


def search_text(text, filename):
    lines = [(n, ln.strip()) for n, ln in enumerate((text or "").splitlines(), 1)]
    counts = Counter(s for _, s in lines if s)
    out = []
    for lineno, stripped in lines:
        if stripped and counts[stripped] > 1:
            out.append({"file": filename, "line": lineno, "column": 1, "text": stripped, "count": counts[stripped]})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s x%d" % (r["file"], r["line"], r["column"], r["text"], r["count"])


def build_json_report(rows, file_count):
    return {"tool": TOOL, "format": "json-report", "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "line", "column", "text", "count"])
    for r in rows:
        writer.writerow([r["file"], r["line"], r["column"], r["text"], r["count"]])
    return buf.getvalue()


def collect_files(root):
    files = {}
    for dirpath, _dirs, names in os.walk(root):
        for name in sorted(names):
            if name.lower().endswith(TEXT_SUFFIXES):
                path = os.path.join(dirpath, name)
                rel = os.path.relpath(path, root)
                with open(path, encoding="utf-8", errors="replace") as fh:
                    files[rel] = fh.read()
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline duplicate-line search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
