#!/usr/bin/env python3
"""line-length-locate - offline line-length range search over local text.

No network, stdlib only. Reports every non-blank stripped line
whose stripped length is within the given bounds, one row per
matching line. Leading/trailing whitespace is stripped before
measuring and reporting; internal spacing and case are preserved
and counted in the length. Blank (empty-after-strip) lines never
match. Each row is {file, line, column, text, length} with column
1 and length the stripped length, sorted by (file, line, column).
See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL = "line-length-locate"
TEXT_SUFFIXES = (".md", ".txt")


def search_text(text, filename, min_length=0, max_length=None):
    if min_length is None:
        min_length = 0
    if max_length is not None and max_length < min_length:
        return []
    out = []
    for lineno, line in enumerate((text or "").splitlines(), 1):
        stripped = line.strip()
        if not stripped:
            continue
        length = len(stripped)
        if length < min_length:
            continue
        if max_length is not None and length > max_length:
            continue
        out.append({"file": filename, "line": lineno, "column": 1, "text": stripped, "length": length})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, min_length=0, max_length=None):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, min_length, max_length))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d len=%d %s" % (r["file"], r["line"], r["column"], r["length"], r["text"])


def build_json_report(rows, file_count, min_length=0, max_length=None):
    return {"tool": TOOL, "format": "json-report", "min_length": min_length or 0, "max_length": max_length, "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "line", "column", "text", "length"])
    for r in rows:
        writer.writerow([r["file"], r["line"], r["column"], r["text"], r["length"]])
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
    ap = argparse.ArgumentParser(description="Offline line-length range search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--min-length", type=int, default=0, dest="min_length")
    ap.add_argument("--max-length", type=int, default=None, dest="max_length")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, args.min_length, args.max_length)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, len(files), args.min_length, args.max_length), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
