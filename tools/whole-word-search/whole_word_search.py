#!/usr/bin/env python3
"""whole-word-search - offline literal whole-word search over local text.

No network, stdlib only. Reports, per line, the first whole-word
occurrence of a literal query in the stripped line. A whole word
means the characters immediately before and after the match (if
any) are not letters, digits or underscore. Query punctuation is
literal. Case-sensitive by default; the ignore-case option
lowercases both sides for comparison while reporting original
text and column in the stripped line. Empty query matches
nothing. Each row is {file, line, column, text} sorted by
(file, line, column). See README.md.
"""
import argparse, csv, io, json, os, re, sys
TOOL = "whole-word-search"
TEXT_SUFFIXES = (".md", ".txt")


def _pattern(word, ignore_case=False):
    flags = re.IGNORECASE if ignore_case else 0
    return re.compile(r"(?<![A-Za-z0-9_])" + re.escape(word) + r"(?![A-Za-z0-9_])", flags)


def search_text(text, filename, word, ignore_case=False):
    if not word:
        return []
    pat = _pattern(word, ignore_case)
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        m = pat.search(stripped)
        if m:
            out.append({"file": filename, "line": lineno, "column": m.start() + 1, "text": stripped})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, word, ignore_case=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, word, ignore_case))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, word, file_count, ignore_case=False):
    return {"tool": TOOL, "format": "json-report", "word": word or "", "ignore_case": bool(ignore_case), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline literal whole-word search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--word", default="")
    ap.add_argument("--ignore-case", action="store_true", dest="ignore_case")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, args.word, args.ignore_case)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.word, len(files), args.ignore_case), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
