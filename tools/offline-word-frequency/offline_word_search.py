#!/usr/bin/env python3
"""offline-word-search - offline whole-word search over local text.

No network, stdlib only. See README.md. Scans local .md/.txt
files line by line, tokenising words as [A-Za-z0-9]+ with an
optional internal apostrophe (e.g. don't). A match is a whole
token equal to the query word, case-insensitive, so 'cat' does
not match 'cats' or 'catalog'. Each match is a row
{file, line, column, text}, 1-based line and column (column is
the character offset of the token), sorted by
(file, line, column). Emits JSON or CSV.
"""
import argparse, csv, io, json, os, re, sys

TOOL = "offline-word-search"
DATASET = "hivepunk-547-db38b7a4/offline-word-search-v1"
TEXT_SUFFIXES = (".md", ".txt")
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)*")


def tokens(line):
    for m in WORD_RE.finditer(line):
        yield m.group(0), m.start() + 1


def search_text(text, filename, word):
    target = (word or "").strip().lower()
    out = []
    if not target:
        return out
    for lineno, line in enumerate(text.splitlines(), 1):
        for token, column in tokens(line):
            if token.lower() == target:
                out.append({"file": filename, "line": lineno, "column": column, "text": line.strip()})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, word):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, word))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, word, file_count):
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "word": (word or "").strip().lower(), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline whole-word search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--word", default="")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    rows = build_index(files, args.word)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.word, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
