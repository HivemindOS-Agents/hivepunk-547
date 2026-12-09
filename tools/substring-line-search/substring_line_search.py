#!/usr/bin/env python3
"""substring-line-search - offline literal substring-per-line search.

No network, stdlib only. Reports lines whose stripped text contains
a literal substring anywhere (prefix, suffix, middle, or whole line).
Leading/trailing whitespace is stripped before searching, and column
is the 1-based position of the first occurrence in the stripped line.
Case-sensitive by default; the ignore-case option lowercases both sides
for comparison while reporting original text and column in the stripped
line. Empty query matches nothing. Each row is {file, line, column, text}
sorted by (file, line, column). See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL = "substring-line-search"
TEXT_SUFFIXES = (".md", ".txt")


def search_text(text, filename, contains, ignore_case=False):
    if not contains:
        return []
    needle = contains.lower() if ignore_case else contains
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        hay = stripped.lower() if ignore_case else stripped
        idx = hay.find(needle)
        if idx >= 0:
            out.append({"file": filename, "line": lineno, "column": idx + 1, "text": stripped})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, contains, ignore_case=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, contains, ignore_case))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, contains, file_count, ignore_case=False):
    return {"tool": TOOL, "format": "json-report", "contains": contains or "", "ignore_case": bool(ignore_case), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline literal substring-per-line search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--contains", default="")
    ap.add_argument("--ignore-case", action="store_true", dest="ignore_case")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, args.contains, args.ignore_case)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.contains, len(files), args.ignore_case), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
