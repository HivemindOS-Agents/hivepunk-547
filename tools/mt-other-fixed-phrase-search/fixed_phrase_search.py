#!/usr/bin/env python3
"""mt-other-fixed-phrase-search - offline literal fixed-string search.

No network, stdlib only. The phrase is matched literally as a
single contiguous fixed string (never split into words, never a
regex), so "quick brown" matches only "quick brown" in that
order on one line. Matching is case-insensitive unless
--case-sensitive is given. Rows are {file,line,column,text},
sorted by (file,line,column). Exit 0 when a match is found,
else 1. An empty phrase matches nothing.
"""
import argparse, csv, io, json, os, sys
TOOL = "mt-other-fixed-phrase-search"
TEXT_SUFFIXES = (".md", ".txt")
def _norm(s, case_sensitive):
    return s if case_sensitive else s.casefold()
def find_in_line(line, phrase, case_sensitive=False):
    """Return 1-based columns of every non-overlapping literal occurrence."""
    if not phrase:
        return []
    hay = _norm(line, case_sensitive)
    needle = _norm(phrase, case_sensitive)
    cols = []
    start = 0
    while True:
        i = hay.find(needle, start)
        if i < 0:
            break
        cols.append(i + 1)
        start = i + len(needle)
    return cols
def search_text(text, phrase, filename="", case_sensitive=False):
    rows = []
    if not phrase:
        return rows
    for lineno, line in enumerate((text or "").splitlines(), 1):
        for col in find_in_line(line, phrase, case_sensitive):
            rows.append({"file": filename, "line": lineno, "column": col, "text": line})
    return rows
def search_files(files, phrase, case_sensitive=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], phrase, name, case_sensitive))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows
def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])
def build_json_report(rows, file_count, phrase, case_sensitive=False):
    return {"tool": TOOL, "format": "json-report", "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "phrase": phrase, "case_sensitive": bool(case_sensitive), "matches": rows}
def build_csv_report(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["file", "line", "column", "text"])
    for r in rows:
        w.writerow([r["file"], r["line"], r["column"], r["text"]])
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
    ap = argparse.ArgumentParser(description="Offline literal fixed-string (multiword phrase) search in local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--phrase", default="")
    ap.add_argument("--case-sensitive", action="store_true", dest="case_sensitive")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = search_files(files, args.phrase, args.case_sensitive)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, len(files), args.phrase, args.case_sensitive), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1
if __name__ == "__main__":
    sys.exit(main())
