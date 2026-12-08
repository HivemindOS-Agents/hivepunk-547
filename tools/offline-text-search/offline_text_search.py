#!/usr/bin/env python3
"""offline-text-search - offline substring/regex search over local text.

No network, stdlib only. See README.md. Scans local .md/.txt
files line by line. Default mode is a case-insensitive
substring search; --regex uses Python re (case-sensitive).
Each match is a row {file, line, column, text}, 1-based line
and column, sorted by (file, line, column). Emits JSON or CSV.
"""
import argparse, csv, io, json, os, re, sys

TOOL = "offline-text-search"
DATASET = "hivepunk-547-db38b7a4/offline-text-search-v1"
TEXT_SUFFIXES = (".md", ".txt")


def search_text(text, filename, query, regex=False):
    if not query:
        return []
    out = []
    if regex:
        pattern = re.compile(query)
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in pattern.finditer(line):
                out.append({"file": filename, "line": lineno, "column": m.start() + 1, "text": line.strip()})
    else:
        needle = query.lower()
        for lineno, line in enumerate(text.splitlines(), 1):
            hay = line.lower()
            start = 0
            while True:
                idx = hay.find(needle, start)
                if idx < 0:
                    break
                out.append({"file": filename, "line": lineno, "column": idx + 1, "text": line.strip()})
                start = idx + len(needle)
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, query, regex=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, query, regex))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, query, regex, file_count):
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "query": query or "", "regex": bool(regex), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "line", "column", "text"])
    for r in rows:
        writer.writerow([r["file"], r["line"], r["column"], r["text"]])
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
    ap = argparse.ArgumentParser(description="Offline substring/regex search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--query", default="")
    ap.add_argument("--regex", action="store_true")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    if args.regex and args.query:
        try:
            re.compile(args.query)
        except re.error as exc:
            print("invalid regex: %s" % exc, file=sys.stderr)
            return 2
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    rows = build_index(files, args.query, args.regex)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.query, args.regex, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
