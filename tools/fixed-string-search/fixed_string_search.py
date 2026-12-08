#!/usr/bin/env python3
"""fixed-string-search - offline literal substring search over local text.

No network, stdlib only. The phrase is literal (no wildcards or
regex); every overlapping starting position is a match, so 'ana'
in 'banana' matches at columns 2 and 4. Case-sensitive by
default; --ignore-case lowercases both line and phrase for
comparison while reporting the original line. Empty phrase
matches nothing. Each match is {file, line, column, text},
1-based, column at match start, sorted by (file, line, column).
See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL = "fixed-string-search"
TEXT_SUFFIXES = (".md", ".txt")


def search_text(text, filename, phrase, ignore_case=False):
    if not phrase:
        return []
    needle = phrase.lower() if ignore_case else phrase
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        hay = line.lower() if ignore_case else line
        start = 0
        while True:
            idx = hay.find(needle, start)
            if idx < 0:
                break
            out.append({"file": filename, "line": lineno, "column": idx + 1, "text": line.strip()})
            start = idx + 1
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, phrase, ignore_case=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, phrase, ignore_case))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, phrase, file_count, ignore_case=False):
    return {"tool": TOOL, "format": "json-report", "phrase": phrase or "", "ignore_case": bool(ignore_case), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline literal substring search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--phrase", default="")
    ap.add_argument("--ignore-case", action="store_true", dest="ignore_case")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, args.phrase, args.ignore_case)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.phrase, len(files), args.ignore_case), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
