#!/usr/bin/env python3
"""fixed-string-search - offline fixed (literal) string search over local text.

No network, stdlib only. Reports every occurrence of a literal
text within each line, including overlapping occurrences: after
a match the search advances by one character, not past the
match, so 'ana' in 'banana' reports columns 2 and 4 and 'aa'
in 'aaaa' reports columns 1, 2 and 3. Matching is per line, so
a match cannot cross lines. Case-sensitive by default; the
ignore-case option lowercases both sides for comparison while
reporting original text. Empty text matches nothing. Each row
is {file, line, column, text} with column at the first character
of the match in the stripped line, sorted by (file, line, column).
See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL = "fixed-string-search"
TEXT_SUFFIXES = (".md", ".txt")


def search_text(text, filename, needle_text, ignore_case=False):
    if not needle_text:
        return []
    needle = needle_text.lower() if ignore_case else needle_text
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        hay = stripped.lower() if ignore_case else stripped
        start = 0
        while True:
            idx = hay.find(needle, start)
            if idx < 0:
                break
            out.append({"file": filename, "line": lineno, "column": idx + 1, "text": stripped})
            # Overlapping: advance by one character after each match,
            # not by len(needle), so overlapping occurrences are counted.
            start = idx + 1
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, needle_text, ignore_case=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, needle_text, ignore_case))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, needle_text, file_count, ignore_case=False):
    return {"tool": TOOL, "format": "json-report", "text": needle_text or "", "ignore_case": bool(ignore_case), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline fixed-string (literal) search over local text files, counting overlapping occurrences.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--text", default="")
    ap.add_argument("--ignore-case", action="store_true", dest="ignore_case")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, args.text, args.ignore_case)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.text, len(files), args.ignore_case), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
