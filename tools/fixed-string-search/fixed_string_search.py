#!/usr/bin/env python3
"""fixed-string-search - offline fixed-string search over local text.

No network, stdlib only. Reports every occurrence of a literal
string (no regex), including overlapping occurrences: after a
find at index i the scan advances by one character, so 'ana'
in 'banana' matches at columns 2 and 4, and 'aa' in 'aaaa'
matches at columns 1, 2, 3. One row per occurrence.
Leading/trailing whitespace is stripped before searching;
internal spacing is preserved, so a multiword literal phrase
such as 'indented phrase' is found in a stripped indented
line with its column counted in the stripped line.
Case-sensitive by default; the ignore-case option folds case.
Empty needle matches nothing.
Each row is {file, line, column, text} with column = 1-based
start of the occurrence in the stripped line, sorted by
(file, line, column). See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL = "fixed-string-search"
TEXT_SUFFIXES = (".md", ".txt")


def find_overlapping(haystack, needle, ignore_case=False):
    """Return 0-based indices of all (possibly overlapping) occurrences."""
    if not needle:
        return []
    hay = haystack.lower() if ignore_case else haystack
    ndl = needle.lower() if ignore_case else needle
    out = []
    start = 0
    while True:
        idx = hay.find(ndl, start)
        if idx < 0:
            break
        out.append(idx)
        start = idx + 1  # advance by 1, not len(needle): allow overlap
    return out


def count_overlapping(text, needle, ignore_case=False):
    return len(find_overlapping(text or "", needle or "", ignore_case))


# Aliases for convenience / compatibility
find_all = find_overlapping
count_occurrences = count_overlapping


def search_text(text, filename, phrase=None, ignore_case=False, needle=None):
    phrase = needle if needle is not None else phrase
    if not phrase:
        return []
    out = []
    for lineno, line in enumerate((text or "").splitlines(), 1):
        stripped = line.strip()
        for idx in find_overlapping(stripped, phrase, ignore_case):
            out.append({"file": filename, "line": lineno, "column": idx + 1, "text": stripped})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, phrase="", ignore_case=False, needle=None):
    """Build a sorted index of every occurrence of phrase in files.

    files maps a filename to its full text. Returns one
    {file, line, column, text} row per occurrence, sorted
    by (file, line, column). Empty or None phrase (or an
    empty needle passed explicitly) matches nothing and
    returns []. This is the function self_test.py imports.
    """
    phrase = needle if needle is not None else phrase
    rows = []
    for name in sorted(files or {}):
        rows.extend(search_text(files[name], name, phrase, ignore_case))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


search_string = search_text
search_files = build_index


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, phrase, file_count, ignore_case=False):
    return {"tool": TOOL, "format": "json-report", "phrase": phrase or "", "needle": phrase or "", "ignore_case": bool(ignore_case), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline fixed-string search over local text files, counting overlapping occurrences.")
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
